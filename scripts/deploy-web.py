"""승인된 8개 웹 릴리스 적용. GitOps 5개, 기존 직접관리 2개, Helm 1개.
자격증명·볼륨·업무 설정을 변경하지 않으며 실패 시 기록 후 중단한다.
"""
from pathlib import Path
import argparse
import json
import subprocess
import time
ROOT=Path(__file__).resolve().parents[1]
STATE=ROOT/'.local/release'
APPS={'canggu':'canggu','gimpo':'gimpo-velero-dashboard','samsung':'traffic-ops','seongnam':'os-monitor-prod','seoul':'k8s-cluster-monitor'}

def git(name,*args):
    base=ROOT.parent/name
    return subprocess.run(['git','-c','safe.directory='+str(base),'-C',str(base),*args],check=True,text=True,capture_output=True)

def refresh(app):
    subprocess.run(['kubectl','annotate','application',app,'-n','argocd','argocd.argoproj.io/refresh=hard','--overwrite'],check=True,stdout=subprocess.DEVNULL)

def wait_ready(item,timeout=300):
    start=time.monotonic();last=None
    while time.monotonic()-start<timeout:
        d=json.loads(subprocess.check_output(['kubectl','get','deployment',item['deployment'],'-n',item['namespace'],'-o','json']))
        image=next(c['image'] for c in d['spec']['template']['spec']['containers'] if c['name']==item['container'])
        status=d.get('status',{});replicas=d['spec'].get('replicas',1)
        progress=(image,status.get('updatedReplicas',0),status.get('readyReplicas',0),status.get('replicas',0))
        if progress!=last:print(item['name'],'rollout',progress,flush=True);last=progress
        if image==item['newImage'] and status.get('observedGeneration',0)>=d['metadata']['generation'] and status.get('updatedReplicas',0)==replicas and status.get('readyReplicas',0)==replicas and status.get('replicas',0)==replicas:
            print(item['name'],'READY',flush=True);return
        time.sleep(5)
    raise RuntimeError(item['name']+' rollout did not reach ready state within '+str(timeout)+'s')

def deploy():
    items=json.loads((STATE/'release.json').read_text());by={x['name']:x for x in items}
    results=[]
    for name in ['canggu','gimpo','seongnam','samsung','seoul','bali','tashkent','pangyo']:
        item=by[name];print('DEPLOY',name,flush=True)
        try:
            # source branches only; non-fast-forward rejection stops instead of forcing.
            git(name,'push','origin','HEAD:refs/heads/'+item['branch'])
            if name in APPS:refresh(APPS[name])
            elif name in ['bali','tashkent']:
                subprocess.run(['kubectl','set','image','deployment/'+item['deployment'],item['container']+'='+item['newImage'],'-n',item['namespace']],check=True,stdout=subprocess.DEVNULL)
            else:
                repo,tag=item['newImage'].rsplit(':',1)
                with (STATE/'pangyo/helm-upgrade.log').open('w') as log:
                    result=subprocess.run(['helm','upgrade','memonest-api',str(ROOT.parent/'pangyo/infra/k8s/helm/memonest'),'--namespace','memonest','--reuse-values','--set-string','image.repository='+repo,'--set-string','image.tag='+tag,'--atomic','--wait','--timeout','5m'],stdout=log,stderr=subprocess.STDOUT,timeout=360)
                if result.returncode:raise RuntimeError('Pangyo Helm upgrade failed; atomic rollback requested, see local log')
            wait_ready(item)
            results.append({'name':name,'status':'ready','image':item['newImage'],'url':item['url']})
        except Exception as error:
            results.append({'name':name,'status':'failed','error':str(error)})
            (STATE/'deployment-results.json').write_text(json.dumps(results,indent=2)+'\n')
            raise
        (STATE/'deployment-results.json').write_text(json.dumps(results,indent=2)+'\n')
    print('OK: all eight web deployments ready',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--deploy',action='store_true',required=True);parser.parse_args();deploy()
