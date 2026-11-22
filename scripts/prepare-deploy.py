"""Update only reviewed image references; no Kubernetes mutation or Git push."""
from pathlib import Path
import json
import re
from scope import assert_projects
ROOT=Path(__file__).resolve().parents[1]
items=json.loads((ROOT/'.local/platform-release/release.json').read_text())
assert_projects(item['project'] for item in items)
by={item['name']:item for item in items}
paths={
 'bali':'bali/demo-app/k8s/web/deployment.yaml',
 'bali-api':'bali/demo-app/k8s/api/deployment.yaml',
 'gimpo':'gimpo/deploy/deployment.yaml',
 'samsung':'samsung/operator/deploy/k8s/20-dashboard.yaml',
 'seoul':'seoul/apps/k8s-cluster-monitor/deploy/k8s/08-deployment.yaml',
 'tashkent':'tashkent/3d-model-factory/portal/k8s/portal.yaml',
}
updates={}
for name,relative in paths.items():
    path=ROOT.parent/relative;text=path.read_text();repository=by[name]['newImage'].rsplit(':',1)[0]
    pattern=r'(?m)^(\s*image:\s*)'+re.escape(repository)+r':[^\s]+'
    text,count=re.subn(pattern,lambda m:m[1]+by[name]['newImage'],text)
    if count!=1:raise RuntimeError('Expected one image reference: '+relative)
    updates[path]=text
for relative,names in [('canggu/deploy/k8s/kustomization.yaml',['canggu']),('seongnam/deploy/overlays/prod/kustomization.yaml',['seongnam','seongnam-api'])]:
    path=ROOT.parent/relative;text=path.read_text()
    for name in names:
        repository,tag=by[name]['newImage'].rsplit(':',1)
        pattern=r'(?m)(^\s*- name: '+re.escape(repository)+r'\s*\n\s*newTag:\s*)[^\n]+'
        text,count=re.subn(pattern,lambda m:m[1]+json.dumps(tag),text)
        if count!=1:raise RuntimeError('Expected one kustomize image: '+name)
    updates[path]=text
for path,text in updates.items():path.write_text(text);print(path.relative_to(ROOT.parent))
