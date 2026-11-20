"""승인된 7개 웹 및 부가 API 릴리스 적용. GitOps 5개, 직접관리 2개.
자격증명·볼륨·업무 설정을 변경하지 않으며 실패 시 기록 후 중단한다.
"""
from pathlib import Path
import argparse
import json
import subprocess
import time
from scope import PROJECTS, assert_projects
ROOT=Path(__file__).resolve().parents[1]
STATE=ROOT/'.local/platform-release'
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
    items=json.loads((STATE/'release.json').read_text())
    assert_projects(x['project'] for x in items)
    results=[]
    for name in ['canggu','gimpo','seongnam','samsung','seoul','bali','tashkent']:
        group=[x for x in items if x['project']==name]
        # All source changes must already be committed and reviewed locally.
        # Recheck live images to stop rather than replace a concurrent deployment.
        for item in group:
            template='{range .spec.template.spec.containers[*]}{.name}{" "}{.image}{"\\n"}{end}'
            output=subprocess.check_output(['kubectl','get','deployment',item['deployment'],'-n',item['namespace'],'-o','jsonpath='+template],text=True)
            current=dict(line.split() for line in output.splitlines() if line.strip())[item['container']]
            if current not in (item['oldImage'],item['newImage']):raise RuntimeError('Concurrent deployment: '+item['name']+' '+current)
        print('DEPLOY',name,flush=True)
        try:
            branch=git(name,'branch','--show-current').stdout.strip()
            if branch not in ('main','canggu-platform'):raise RuntimeError('Unexpected source branch '+branch)
            git(name,'push','origin','HEAD:refs/heads/'+branch)
            if name in APPS:
                refresh(APPS[name])
            else:
                # API first; its additive schema remains compatible with the old UI.
                for item in sorted(group,key=lambda x:0 if x['name'].endswith('-api') else 1):
                    subprocess.run(['kubectl','set','image','deployment/'+item['deployment'],item['container']+'='+item['newImage'],'-n',item['namespace']],check=True,stdout=subprocess.DEVNULL)
                    wait_ready(item)
            for item in group:
                wait_ready(item)
                results.append({'name':item['name'],'status':'ready','image':item['newImage'],'url':item.get('url')})
        except Exception as error:
            results.append({'name':name,'status':'failed','error':str(error)})
            (STATE/'deployment-results.json').write_text(json.dumps(results,indent=2)+'\n')
            raise
        (STATE/'deployment-results.json').write_text(json.dumps(results,indent=2)+'\n')
    print('OK: all seven web services and their account APIs ready',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--deploy',action='store_true',required=True);parser.parse_args();deploy()
