"""공통화가 업무 로직·숨김·편집기 기하를 바꾸지 않는지 검사한다."""
import ast
import importlib.util
import json
from pathlib import Path
import re
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
BASELINES = json.loads((ROOT/'tests/contract-baselines.json').read_text())
sys.path.insert(0, str(ROOT / 'scripts'))
import build
import integrate

class ContractTests(unittest.TestCase):
    def test_generated_assets_match(self):
        for name,text in build.outputs().items():
            with self.subTest(file=name): self.assertEqual((ROOT/name).read_text(),text)
    def test_all_seven_integrations_are_current(self):
        self.assertEqual(len(build.PROJECTS),7)
        for name,text in integrate.desired().items():
            with self.subTest(file=name): self.assertEqual((ROOT.parent/name).read_text(),text)
    def test_theme_tokens_complete_and_acyclic(self):
        css=(ROOT/'dist/web-standard.css').read_text()
        declared=set(re.findall(r'--(ws-[\w-]+)\s*:',css))
        for name in build.PROJECTS:
            text=(ROOT/('dist/projects/'+name+'.css')).read_text()
            self.assertFalse(set(re.findall(r'var\(--(ws-[\w-]+)',text))-declared,name)
        self.assertIn(':root:not(.ws-theme-light):not(.ws-theme-dark)',css)
    def test_no_global_hidden_or_editor_geometry_override(self):
        css=(ROOT/'src/base/base.css').read_text()
        self.assertNotRegex(css,r'\b(display|height|overflow|position)\s*:')
        css=(ROOT/'integrations/projects/pangyo.css').read_text()
        self.assertNotRegex(css,r'\b(height|overflow|position|padding-bottom|display)\s*:')
    def test_samsung_business_ast_preserved(self):
        original=ROOT/'.local/originals'/integrate.SAMSUNG
        if not original.exists(): self.skipTest('local original snapshot unavailable')
        authorized={'_auth_middleware','login_form','login_submit','settings_submit'}
        def functions(text):
            return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name not in authorized}
        before=functions(original.read_text());after=functions((ROOT.parent/integrate.SAMSUNG).read_text())
        for name,value in before.items():
            with self.subTest(function=name):self.assertEqual(after.get(name),value)
    def test_bali_handlers_preserved(self):
        for name in ['pages/Login.jsx','pages/Notes.jsx','components/NoteForm.jsx']:
            rel='bali/demo-app/web/src/'+name
            original=ROOT/'.local/originals'/rel
            if not original.exists(): self.skipTest('local original snapshot unavailable')
            a=original.read_text();b=(ROOT.parent/rel).read_text()
            if name=='pages/Notes.jsx':
                b=b.replace('function Notes({ username, onLogout, canWrite = true }) {','function Notes({ username, onLogout }) {').replace('{canWrite && <section style={S.formSection}>','<section style={S.formSection}>').replace('<NoteForm onSave={handleSave} saving={saving} />\n        </section>}','<NoteForm onSave={handleSave} saving={saving} />\n        </section>')
            # 모든 함수/핸들러/JSX를 원본과 비교; 변경은 상단 스타일 상수에 한정한다.
            fn='function '+{'pages/Login.jsx':'Login','pages/Notes.jsx':'Notes','components/NoteForm.jsx':'NoteForm'}[name]+'('
            self.assertEqual(a[a.index(fn):],b[b.index(fn):],name)
    def test_samsung_generated_block_single(self):
        text=(ROOT.parent/integrate.SAMSUNG).read_text()
        self.assertEqual(text.count('# BEGIN WEB STANDARD GENERATED UI'),1)
    def test_html_classes_on_root_preserve_attributes(self):
        text='<html lang="ko" class="existing"><body hidden></body></html>'
        result=integrate.root_class(text,'pangyo')
        self.assertIn('lang="ko"',result)
        self.assertIn('existing ws-app ws-project-pangyo',result)
        self.assertIn('<body hidden>',result)
        self.assertEqual(integrate.root_class(result,'pangyo'),result)

    def test_semantic_text_contrast(self):
        css=(ROOT/'src/themes/themes.css').read_text()
        def rgb(value):
            return [int(value[i:i+2],16)/255 for i in (1,3,5)]
        def luminance(value):
            c=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb(value)]
            return sum(a*b for a,b in zip(c,[.2126,.7152,.0722]))
        for selector in [':root, .ws-theme-light', '.ws-theme-dark']:
            block=css.split(selector+' {')[-1].split('}')[0]
            colors=dict(re.findall(r'--ws-([a-z-]+): (#[a-f0-9]{6});',block))
            for fg,bg in [('text','bg'),('text','panel'),('muted','bg'),('muted','panel'),('on-accent','accent'),('success','success-bg'),('warning','warning-bg'),('danger','danger-bg')]:
                a,b=sorted([luminance(colors[fg]),luminance(colors[bg])])
                with self.subTest(theme=selector,fg=fg,bg=bg): self.assertGreaterEqual((b+.05)/(a+.05),4.5)

    def test_entrypoints_only_add_css_import(self):
        for project,(_,_,entry) in integrate.CLIENTS.items():
            if not entry: continue
            original=ROOT/'.local/originals'/entry
            if not original.exists(): continue
            current=(ROOT.parent/entry).read_text()
            line="import './ui/web-standard.css';\n" if project=='pangyo' else "import './web-standard.css';\n"
            current=re.sub(r"^import './(?:ui/)?web-standard-auth.js';\n",'',current,flags=re.M)
            if project=='gimpo':
                current=current.replace("import { refreshAccess } from './web-access';\n\n",'')
                start=current.index('async function bootstrap() {\n');end=current.index('\n}\nbootstrap()',start)
                body=current[start+len('async function bootstrap() {\n'):end].replace('  await refreshAccess();\n','',1)
                current=current[:start]+''.join(part[2:] if part.startswith('  ') else part for part in body.splitlines(keepends=True))+'\n'
            self.assertEqual(current.replace(line,''),original.read_text(),entry)
    def test_gimpo_script_logic_preserved(self):
        replacements={'#909399':'var(--ws-muted)', '#606266':'var(--ws-text)', '#c0c4cc':'var(--ws-muted)', '#f56c6c':'var(--ws-danger)', '#e6a23c':'var(--ws-warning)', '#67c23a':'var(--ws-success)'}
        names=set(integrate.desired())|{'gimpo/frontend/src/views/'+name for name in ['BackupsView.vue','RestoresView.vue','SchedulesView.vue','StorageView.vue','HealthView.vue']}
        for name in names:
            if not name.startswith('gimpo/') or not name.endswith('.vue'): continue
            original=ROOT/'.local/originals'/name
            if original.exists():before=original.read_text()
            else:
                import subprocess
                before=subprocess.check_output(['git','-c','safe.directory='+str(ROOT.parent/'gimpo'),'-C',str(ROOT.parent/'gimpo'),'show',BASELINES['gimpo']+':'+name.removeprefix('gimpo/')],text=True)
            after=(ROOT.parent/name).read_text()
            for key,value in replacements.items(): before=before.replace(key,value)
            if name.endswith('/OverviewView.vue'):continue  # 전용 집계 계약은 실제 서버/브라우저로 검증한다.
            after=after.replace("import { computed as accessComputed } from 'vue';\nimport { webAccess } from '@/web-access';\nconst canWrite = accessComputed(() => webAccess.role === 'admin');\n",'').replace("import { webAccess } from '@/web-access';\n",'').replace("  if (!webAccess.pages.includes('overview')) return;\n",'').replace('canWrite.value ? api.listBackups() : Promise.resolve([])','api.listBackups()').replace('if (canWrite.value && route.query.from)','if (route.query.from)')
            self.assertEqual(re.findall(r'<script[^>]*>(.*?)</script>',before,re.S),re.findall(r'<script[^>]*>(.*?)</script>',after,re.S),name)
    def test_application_tracked_changes_stay_in_authorized_scope(self):
        import subprocess
        approved=set(integrate.desired())|{'gimpo/.gitignore','gimpo/deploy/kustomization.yaml','gimpo/deploy/web-accounts.yaml','gimpo/backend/src/server.ts','gimpo/backend/src/routes/overview.ts','gimpo/backend/src/routes/health.ts','gimpo/frontend/src/views/OverviewView.vue','gimpo/frontend/src/views/BackupsView.vue','gimpo/frontend/src/views/RestoresView.vue','gimpo/frontend/src/views/SchedulesView.vue','gimpo/frontend/src/views/StorageView.vue','gimpo/frontend/src/views/HealthView.vue','gimpo/frontend/src/api/client.ts','gimpo/frontend/src/router.ts','gimpo/frontend/src/web-access.ts','gimpo/frontend/src/views/SettingsView.vue','gimpo/backend/src/access/web_access.ts','gimpo/backend/src/access/page-catalog.json','gimpo/backend/src/access/login-template.json','gimpo/frontend/public/ws-login.css','gimpo/frontend/public/ws-theme.js','samsung/operator/k8s_traffic_operator/dashboard/auth.py','samsung/operator/k8s_traffic_operator/dashboard/accounts.py','samsung/operator/k8s_traffic_operator/dashboard/page_policy.py','samsung/operator/tests/test_web_accounts.py','bali/demo-app/api/models/schemas.py','bali/demo-app/api/main.py','bali/demo-app/api/dependencies.py','bali/demo-app/api/routers/auth.py','bali/demo-app/api/core/web_access.py','bali/demo-app/api/core/page_policy.py','bali/demo-app/api/tests/test_page_access.py','bali/demo-app/api/tests/test_api.py','bali/demo-app/web/src/App.jsx','bali/demo-app/web/src/components/PlatformGate.jsx','tashkent/3d-model-factory/portal/app/main.py','tashkent/3d-model-factory/portal/app/templates/settings.html','tashkent/3d-model-factory/portal/app/web_access.py','tashkent/3d-model-factory/portal/app/page_policy.py','tashkent/3d-model-factory/portal/app/bootstrap.py','tashkent/3d-model-factory/portal/app/web_login.html','tashkent/3d-model-factory/portal/app/static/web-standard-theme.js','seongnam/src/api/access.py','seongnam/src/api/page_policy.py','seongnam/src/api/dependencies.py','seongnam/src/api/routers/auth.py','seongnam/dashboard/app.js','seongnam/tests/unit/test_page_access.py','seoul/apps/k8s-cluster-monitor/frontend/static/js/app.js','seoul/apps/k8s-cluster-monitor/backend/app/auth.py','seoul/apps/k8s-cluster-monitor/backend/app/page_policy.py','seoul/apps/k8s-cluster-monitor/backend/tests/test_page_access.py','seoul/apps/k8s-cluster-monitor/backend/app/models.py','seoul/apps/k8s-cluster-monitor/backend/app/api/routes_auth.py','seoul/apps/k8s-cluster-monitor/backend/app/api/routes_findings.py','seoul/apps/k8s-cluster-monitor/backend/app/api/routes_runs.py','canggu/hub/app/core/auth.py','canggu/hub/app/core/page_policy.py','canggu/hub/app/db/models.py','canggu/hub/app/db/crud.py','canggu/hub/app/api/auth.py','canggu/hub/app/api/live.py','canggu/hub/app/agentlink/manager.py','canggu/hub/tests/test_page_permissions.py','bali/demo-app/k8s/api/deployment.yaml','bali/demo-app/k8s/web/deployment.yaml','canggu/deploy/k8s/kustomization.yaml','gimpo/deploy/deployment.yaml','samsung/operator/deploy/k8s/20-dashboard.yaml','seongnam/deploy/overlays/prod/kustomization.yaml','seoul/apps/k8s-cluster-monitor/deploy/k8s/08-deployment.yaml','tashkent/3d-model-factory/portal/k8s/portal.yaml'}
        for project in build.PROJECTS:
            base=ROOT.parent/project
            result=subprocess.run(['git','-c','safe.directory='+str(base),'-C',str(base),'diff','--name-only'],capture_output=True,text=True,check=True)
            changed={project+'/'+line for line in result.stdout.splitlines()}
            self.assertFalse(changed-approved,project+' changed outside web scope')

    def test_explicitly_excluded_pangyo_never_integrated(self):
        import scope
        self.assertNotIn('pangyo',build.PROJECTS)
        self.assertFalse(any(name.startswith('pangyo/') for name in integrate.desired()))
        with self.assertRaises(ValueError): scope.assert_projects(['pangyo'])
    def test_pangyo_pending_files_remain_frozen(self):
        import hashlib,json
        snapshot=ROOT/'.local/exclusions/pangyo.json'
        if not snapshot.exists(): self.skipTest('local exclusion snapshot unavailable')
        for name,digest in json.loads(snapshot.read_text()).items():
            self.assertEqual(hashlib.sha256((ROOT.parent/name).read_bytes()).hexdigest(),digest,name)


class TashkentNativeContractTests(unittest.TestCase):
    def test_existing_business_handlers_are_preserved(self):
        import subprocess
        base=ROOT.parent/'tashkent'
        name='3d-model-factory/portal/app/main.py'
        original=subprocess.check_output(['git','-c','safe.directory='+str(base),'-C',str(base),'show',BASELINES['tashkent']+':'+name],text=True)
        # 기존 진단 출력에서 DB 연결 문자열을 노출하지 않는 표현 변경만 허용한다.
        original=original.replace('f"DATABASE_URL={DATABASE_URL}",','"DATABASE_URL=[configured]",')
        before={n.name:ast.dump(n,include_attributes=False) for n in ast.parse(original).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
        after={n.name:ast.dump(n,include_attributes=False) for n in ast.parse((base/name).read_text()).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
        self.assertEqual(set(after)-set(before),{'personal_settings'})
        for name,body in before.items():
            with self.subTest(handler=name):self.assertEqual(after.get(name),body)


class NativeSyntaxTests(unittest.TestCase):
    def test_changed_native_python_files_compile_without_execution(self):
        import subprocess
        import scope
        import runpy
        targets=runpy.run_path(str(ROOT/'scripts/sync-server.py'))['TARGETS']
        names={name for name in targets if name.endswith('.py')}
        for project in scope.PROJECTS:
            base=ROOT.parent/project
            result=subprocess.run(['git','-c','safe.directory='+str(base),'-C',str(base),'diff','--name-only'],capture_output=True,text=True,check=True)
            names.update(project+'/'+name for name in result.stdout.splitlines() if name.endswith('.py'))
        server_sources=runpy.run_path(str(ROOT/'scripts/release-web.py'))['SERVER']
        for source,_,files in server_sources.values():
            names.update(source+'/'+file for file in files if file.endswith('.py'))
        # 새 서버 어댑터도 추적 상태와 무관하게 검사한다.
        names.update(['bali/demo-app/api/core/web_access.py','seongnam/src/api/access.py','samsung/operator/k8s_traffic_operator/dashboard/accounts.py'])
        for name in sorted(names):
            with self.subTest(file=name):compile((ROOT.parent/name).read_text(),name,'exec')
