"""현재 운영 digest 위에 웹 표현 파일만 올리는 제한된 릴리스 도구.
기본은 준비이며 build/push는 별도 명시해야 한다. Kubernetes 자원은 여기서 변경하지 않는다.
"""
from pathlib import Path
import argparse
import ast
import concurrent.futures
import hashlib
import json
import re
import shutil
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
STATE=ROOT/'.local/release'
sys.path.insert(0,str(ROOT/'scripts'))
from integrate import root_class

def copy_tree(source,target):
    for file in source.rglob('*'):
        if file.is_file() and not file.name.endswith('.map'):
            dest=target/file.relative_to(source);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(file,dest)

def prepare():
    baseline=json.loads((STATE/'baseline.json').read_text())
    revision=subprocess.check_output(['git','-c','safe.directory='+str(ROOT),'-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
    tag=revision[:12]
    registry=baseline[0]['image' if 'image' in baseline[0] else 'oldImage'].split('/')[0]
    entries=[]
    for item in baseline:
        name=item['name'];folder=STATE/name;original=folder/'original';payload=folder/'payload'
        if payload.exists():raise RuntimeError('Payload already exists: '+name)
        payload.mkdir()
        css=(ROOT/('dist/projects/'+name+'.css')).read_text()
        if name in ['canggu','gimpo']:
            source=ROOT.parent/({'canggu':'canggu/web/dist','gimpo':'gimpo/frontend/dist'}[name])
            copy_tree(source,payload)
        elif name=='bali':
            # 운영 번들에서 표시용 문자열만 치환한다. /demo-app API base/로그아웃 이동은 보존.
            replacements={'#F7F6F3':'var(--ws-bg)','#FFFFFF':'var(--ws-panel)','#E4E2DC':'var(--ws-border)','#2563EB':'var(--ws-accent)','#6B6966':'var(--ws-muted)','#DC2626':'var(--ws-danger)','#FEF2F2':'var(--ws-danger-bg)','#FECACA':'var(--ws-danger-border)','#FAFAF8':'var(--ws-panel)','#1A1917':'var(--ws-text)',"'Inter', -apple-system, sans-serif":'var(--ws-font)'}
            old=next((original/'static/js').glob('main.*.js'));js=old.read_text();updated=js
            for before,after in replacements.items():updated=updated.replace(json.dumps(before),json.dumps(after))
            updated=updated.replace('color:"#fff"','color:"var(--ws-on-accent)"')
            if updated==js:raise RuntimeError('Bali style literals not found')
            new_name='main.ws030-'+hashlib.sha256(updated.encode()).hexdigest()[:12]+'.js'
            dest=payload/'static/js'/new_name;dest.parent.mkdir(parents=True);dest.write_text(updated)
            html=root_class((original/'index.html').read_text(),name).replace(old.name,new_name)
            # 기존 API 경로와 base는 반드시 그대로 유지한다.
            if '<base href="/demo-app/"' not in html:raise RuntimeError('Bali production base tag missing')
            manifest=json.loads((original/'asset-manifest.json').read_text())
            manifest=json.loads(json.dumps(manifest).replace(old.name,new_name))
            (payload/'asset-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
            # 이전 Google Font import는 화면 기능과 무관한 외부 의존성이므로 제거한다.
            for old_css in (original/'static/css').glob('*.css'):
                text=re.sub(r'@import\s+(?:url\([^)]*\)|["\'][^"\']*["\'])\s*;', '', old_css.read_text())
                new_css='main.ws030-'+hashlib.sha256(text.encode()).hexdigest()[:12]+'.css'
                dest=payload/'static/css'/new_css;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(text)
                html=html.replace(old_css.name,new_css)
            css_file='web-standard-'+hashlib.sha256(css.encode()).hexdigest()[:12]+'.css'
            (payload/'static/css'/css_file).write_text(css)
            html=html.replace('</head>','<link rel="stylesheet" href="./static/css/'+css_file+'" data-web-standard="0.3.0"></head>')
            (payload/'index.html').write_text(html)
            # 이미지의 실행 번들에서는 UI 문자열만 달라야 한다.
            (folder/'bali-replacements.json').write_text(json.dumps(replacements,indent=2)+'\n')
        elif name in ['pangyo','seongnam','seoul']:
            html=root_class((original/'index.html').read_text(),name)
            file='web-standard.css' if name=='pangyo' else 'css/web-standard.css'
            dest=payload/file;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(css)
            html=html.replace('</head>','<link rel="stylesheet" href="./'+file+'?v=0.3.0" data-web-standard="0.3.0">\n</head>')
            if name=='seongnam':html=html.replace('<label class="muted">사용자명</label>','<label class="muted" for="login-username">사용자명</label>').replace('<label class="muted">비밀번호</label>','<label class="muted" for="login-password">비밀번호</label>')
            (payload/'index.html').write_text(html)
            if name=='pangyo':
                sw=(original/'sw.js').read_text()
                match=re.search(r'const ASSETS = (\[.*?\]);',sw)
                assets=json.loads(match.group(1));assets.append('./web-standard.css?v=0.3.0')
                cache='memonest-static-ws030-'+hashlib.sha256((html+css+json.dumps(sorted(set(assets)))).encode()).hexdigest()[:12]
                sw=re.sub(r'const CACHE_NAME = [^;]+;', 'const CACHE_NAME = '+json.dumps(cache)+';',sw)
                sw=sw[:sw.index('const ASSETS = ')]+re.sub(r'const ASSETS = \[.*?\];','const ASSETS = '+json.dumps(sorted(set(assets)))+';',sw[sw.index('const ASSETS = '):],count=1)
                # 서비스워커 알고리즘은 상수 외에 변경하지 않는다.
                before=re.sub(r'const (CACHE_NAME|ASSETS) = [^\n]+;', '',(original/'sw.js').read_text())
                after=re.sub(r'const (CACHE_NAME|ASSETS) = [^\n]+;', '',sw)
                assert before==after
                (payload/'sw.js').write_text(sw)
        elif name=='samsung':
            text=(original/'app.py').read_text()
            if '# BEGIN WEB STANDARD GENERATED UI' in text:raise RuntimeError('already integrated Samsung base')
            text=root_class(text,name)
            block='# BEGIN WEB STANDARD GENERATED UI\n_STYLE += """\n'+css+'"""\n# END WEB STANDARD GENERATED UI\n\n'
            text=text.replace('_PAGE_TEMPLATE =',block+'_PAGE_TEMPLATE =',1)
            (payload/'app.py').write_text(text)
            def logic(value):
                tree=ast.parse(value)
                tree.body=[n for n in tree.body if not (isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id in ['_STYLE','_PAGE_TEMPLATE','_AUTH_PAGE_TEMPLATE'] for x in n.targets)) and not (isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Name) and n.target.id=='_STYLE')]
                return ast.dump(tree,include_attributes=False)
            assert logic(text)==logic((original/'app.py').read_text())
        elif name=='tashkent':
            html=root_class((original/'templates/base.html').read_text(),name)
            if 'name="viewport"' not in html:html=html.replace('<head>','<head>\n<meta name="viewport" content="width=device-width, initial-scale=1">')
            html=html.replace('</head>','<link rel="stylesheet" href="/static/web-standard.css?v=0.3.0" data-web-standard="0.3.0">\n</head>')
            (payload/'templates').mkdir();(payload/'templates/base.html').write_text(html)
            (payload/'static').mkdir();(payload/'static/web-standard.css').write_text(css)
        else:raise RuntimeError(name)
        # React bundle에 이미 포함된 canggu/gimpo 외에는 공통 표현 스크립트를 정적으로 연결한다.
        if name in ['bali','pangyo','seongnam','seoul']:
            auth=(ROOT/'dist/auth.js').read_text()
            relative='static/js/web-standard-auth.js' if name=='bali' else 'js/web-standard-auth.js' if name=='seoul' else 'web-standard-auth.js'
            target=payload/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(auth)
            f=payload/'index.html';text=f.read_text();text=re.sub(r'<script data-ws-auth[^>]*>.*?</script>\s*','',text,flags=re.S);text=text.replace('</body>','<script data-ws-auth src="./'+relative+'?v=0.3.0" defer></script>\n</body>');f.write_text(text)
            if name=='pangyo':
                f=payload/'sw.js';sw=f.read_text();match=re.search(r'const ASSETS = (\[.*?\]);',sw);assets=json.loads(match.group(1));assets.append('./web-standard-auth.js?v=0.3.0');sw=re.sub(r'const ASSETS = \[.*?\];','const ASSETS = '+json.dumps(sorted(set(assets)))+';',sw,count=1);sw=re.sub(r'const CACHE_NAME = [^;]+;','const CACHE_NAME = "memonest-static-ws030-'+hashlib.sha256((text+css+auth).encode()).hexdigest()[:12]+'";',sw);f.write_text(sw)
        if name=='samsung':
            # 템플릿과 정적 스타일만 변경된 로컬 파일; 라우트/인증 AST 불변은 계약 검사로 보장한다.
            (payload/'app.py').write_text((ROOT.parent/'samsung/operator/k8s_traffic_operator/dashboard/app.py').read_text())
        # 웹 표시 버전은 백엔드 health 버전과 별도로 식별한다.
        if name in ['canggu','gimpo']:
            f=payload/'index.html';text=f.read_text().replace('</head>','<meta name="web-standard-version" content="0.3.0">\n</head>');f.write_text(text)
        repository=item['oldImage'].rsplit(':',1)[0] if name!='pangyo' else registry+'/memonest-api'
        image=repository+':'+tag
        dockerfile='FROM '+item['base']+'\nLABEL org.opencontainers.image.version="web-standard-0.3.0" org.opencontainers.image.revision="'+revision+'"\nCOPY payload/ '+item['webPath'].rstrip('/')+'/\n'
        (folder/'Dockerfile').write_text(dockerfile)
        item.update({'newImage':image,'revision':revision,'tag':tag,'payloadSha256':{str(f.relative_to(payload)):hashlib.sha256(f.read_bytes()).hexdigest() for f in payload.rglob('*') if f.is_file()}})
        entries.append(item);print(name,'prepared',len(item['payloadSha256']),'web files')
    (STATE/'release.json').write_text(json.dumps(entries,indent=2)+'\n')

def images(action):
    items=json.loads((STATE/'release.json').read_text())
    def run(item):
        name=item['name'];folder=STATE/name
        cmd=['docker','build','--network=none','-t',item['newImage'],str(folder)] if action=='build' else ['docker','push',item['newImage']]
        with (folder/(action+'.log')).open('w') as out:
            result=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT,timeout=600)
        if result.returncode:raise RuntimeError(name+' '+action+' failed; see local log')
        print(name,action,'OK',flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(run,items))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['prepare','build','push']);args=parser.parse_args()
    prepare() if args.action=='prepare' else images(args.action)
