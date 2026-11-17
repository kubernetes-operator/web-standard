"""브라우저 검사 전용: 실제 서버 템플릿을 로컬 fixture로 렌더한다. 업무 모듈은 실행하지 않는다."""
import ast
import os
from pathlib import Path
import jinja2
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'.local/fixtures'; OUT.mkdir(parents=True,exist_ok=True)
release=os.environ.get('WEB_STANDARD_RELEASE')=='1'
source=ROOT/'.local/release/samsung/payload/app.py' if release else ROOT.parent/'samsung/operator/k8s_traffic_operator/dashboard/app.py'
ns={}
for node in ast.parse(source.read_text()).body:
    if isinstance(node,ast.Assign) and any(isinstance(n,ast.Name) and n.id in ['_STYLE','_PAGE_TEMPLATE','_AUTH_PAGE_TEMPLATE'] for n in node.targets):
        exec(compile(ast.Module(body=[node],type_ignores=[]),str(source),'exec'),ns)
    elif isinstance(node,ast.AugAssign) and isinstance(node.target,ast.Name) and node.target.id=='_STYLE':
        exec(compile(ast.Module(body=[node],type_ignores=[]),str(source),'exec'),ns)
(OUT/'samsung.html').write_text(ns['_AUTH_PAGE_TEMPLATE'].format(title='TrafficPolicy',style=ns['_STYLE'],prefix='/samsung',nav='',userbox='',body='<section class="auth-card"><h2>로그인</h2><form><div class="field"><label for="user">사용자명</label><input id="user"></div><button class="btn" type="button">로그인</button></form></section>'))
base=ROOT.parent/'tashkent/3d-model-factory/portal/app/templates'
paths=[ROOT/'.local/release/tashkent/payload/templates',ROOT/'.local/release/tashkent/original/templates'] if release else [base]
env=jinja2.Environment(loader=jinja2.FileSystemLoader(paths),autoescape=True)
text=env.get_template('new_product.html').render(presets=[])
text=text.replace('/static/','/tashkent/static/')
(OUT/'tashkent.html').write_text(text)
print('OK: rendered Samsung shell and Tashkent product form fixtures')
