"""Build scoped UI/account overlays on immutable existing runtime images.
No dependencies, environment files, credentials or application data enter contexts.
"""
from pathlib import Path
import argparse
import concurrent.futures
import hashlib
import json
import subprocess
from scope import PROJECTS, assert_projects
ROOT=Path(__file__).resolve().parents[1]
STATE=ROOT/'.local/platform-release'
REGISTRY='registry.local.cloud:5000/'
# Explicit source -> runtime directory mappings. Only reviewed account/API modules.
SERVER={
 'canggu':('canggu/hub/app','/app/app',['core/auth.py','core/page_policy.py','db/models.py','db/crud.py','api/auth.py','api/live.py','agentlink/manager.py']),
 'samsung':('samsung/operator/k8s_traffic_operator/dashboard','/app/k8s_traffic_operator/dashboard',['app.py','auth.py','accounts.py','page_policy.py']),
 'seoul':('seoul/apps/k8s-cluster-monitor/backend/app','/app/app',['auth.py','page_policy.py','models.py','api/routes_auth.py','api/routes_findings.py','api/routes_runs.py']),
 'tashkent':('tashkent/3d-model-factory/portal/app','/app',['main.py','web_access.py','bootstrap.py','page_policy.py','web_login.html']),
 'bali-api':('bali/demo-app/api','/app',['dependencies.py','main.py','models/schemas.py','routers/auth.py','core/web_access.py','core/page_policy.py']),
 'seongnam-api':('seongnam/src/api','/app/src/api',['dependencies.py','routers/auth.py','access.py','page_policy.py']),
}
TREES={
 'bali':[('bali/demo-app/web/build','/usr/share/nginx/html')],
 'canggu':[('canggu/web/dist','/app/web_dist')],
 'gimpo':[('gimpo/frontend/dist','/app/public'),('gimpo/backend/dist','/app/backend/dist')],
 'seongnam':[('seongnam/dashboard','/usr/share/nginx/html')],
 'seoul':[('seoul/apps/k8s-cluster-monitor/frontend/static','/app/frontend/static')],
 'tashkent':[('tashkent/3d-model-factory/portal/app/templates','/app/templates'),('tashkent/3d-model-factory/portal/app/static','/app/static')],
}

def prepare():
    revision=subprocess.check_output(['git','-c','safe.directory='+str(ROOT),'-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
    baseline=json.loads((ROOT/'.local/release/baseline.json').read_text())
    entries=[dict(x) for x in baseline if x['name'] in PROJECTS]
    assert_projects(x['name'] for x in entries)
    entries += [
      dict(name='bali-api',project='bali',namespace='demo-app',deployment='api',container='api',oldImage=REGISTRY+'demo-app-api:202606140002',base=REGISTRY+'demo-app-api@sha256:ea2f7482c3c27abe89ca8ad8f2b61c9b3b35cc895d1bca5645c00c1238499512'),
      dict(name='seongnam-api',project='seongnam',namespace='os-monitor',deployment='os-monitor-api',container='api',oldImage=REGISTRY+'os-monitor/api:ad7a566',base=REGISTRY+'os-monitor/api@sha256:5e5beb25197a46b421b8ccd22dcb886c3df92784232776ba2ee4663251fcd67b')]
    # Capture only container names/images; never fetch runtime env or Secret values.
    for item in entries:
        template='{range .spec.template.spec.containers[*]}{.name}{" "}{.image}{"\\n"}{end}'
        output=subprocess.check_output(['kubectl','get','deployment',item['deployment'],'-n',item['namespace'],'-o','jsonpath='+template],text=True)
        images=dict(line.split() for line in output.splitlines() if line.strip())
        current=images[item['container']]
        info=json.loads(subprocess.check_output(['docker','image','inspect',current,'--format','{{json .RepoDigests}}'],text=True))
        repository=current.split('@')[0].rsplit(':',1)[0]
        digest=next((value for value in info if value.startswith(repository+'@sha256:')),None)
        if digest is None:raise RuntimeError('No immutable digest for '+current)
        item.update(oldImage=current,base=digest)
    for item in entries:
        name=item['name']; item.setdefault('project',name)
        assert_projects([item['project']])
        folder=STATE/name; payload=folder/'payload'
        if folder.exists():raise RuntimeError('Refusing to overwrite prepared context: '+name)
        payload.mkdir(parents=True)
        def copy(source,target):
            if source.suffix in ('.map','.pyc') or '__pycache__' in source.parts:return
            if source.name.startswith('.') or source.name.endswith(('.env','.db','.sqlite')):raise RuntimeError('Forbidden payload: '+str(source))
            destination=payload/target.lstrip('/');destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(source.read_bytes())
        for source,target in TREES.get(name,[]):
            source=ROOT.parent/source
            if not source.is_dir():raise RuntimeError('Missing built UI: '+str(source))
            for file in sorted(source.rglob('*')):
                if file.is_file():copy(file,target+'/'+file.relative_to(source).as_posix())
        if name in SERVER:
            source,target,files=SERVER[name]
            for file in files:copy(ROOT.parent/source/file,target+'/'+file)
        if name=='bali':
            html=payload/'usr/share/nginx/html/index.html'
            text=html.read_text()
            if '<base ' in text:raise RuntimeError('Unexpected existing base')
            html.write_text(text.replace('<head>','<head><base href="/demo-app/">',1))
            if '/demo-app' not in ''.join(p.read_text() for p in (payload/'usr/share/nginx/html/static/js').glob('*.js')):raise RuntimeError('Missing production API prefix')
        hashes={p.relative_to(payload).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(payload.rglob('*')) if p.is_file()}
        if not hashes:raise RuntimeError('Empty payload '+name)
        digest=hashlib.sha256(json.dumps({'base':item['base'],'files':hashes},sort_keys=True).encode()).hexdigest()
        image=item['oldImage'].rsplit(':',1)[0]+':'+revision[:12]
        dockerfile='FROM '+item['base']+'\nLABEL org.opencontainers.image.version="web-standard-0.4.0"\nCOPY payload/ /\n'
        (folder/'Dockerfile').write_text(dockerfile)
        item.update(newImage=image,revision=revision,payloadSha256=hashes,payloadDigest=digest)
        print(name,len(hashes),'files',image,flush=True)
    (STATE/'release.json').write_text(json.dumps(entries,indent=2)+'\n')

def images(action):
    items=json.loads((STATE/'release.json').read_text())
    assert_projects(x['project'] for x in items)
    def run(item):
        folder=STATE/item['name']
        # Reject stale contexts before either building or publishing.
        actual={p.relative_to(folder/'payload').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((folder/'payload').rglob('*')) if p.is_file()}
        if actual!=item['payloadSha256']:raise RuntimeError('Changed context '+item['name'])
        command=['docker','build','--network=none','-t',item['newImage'],str(folder)] if action=='build' else ['docker','push',item['newImage']]
        with (folder/(action+'.log')).open('w') as log:
            subprocess.run(command,check=True,stdout=log,stderr=subprocess.STDOUT,timeout=600)
        print(item['name'],action,'OK',flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(run,items))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['prepare','build','push']);args=parser.parse_args()
    prepare() if args.action=='prepare' else images(args.action)
