"""공통화가 업무 로직·숨김·편집기 기하를 바꾸지 않는지 검사한다."""
import ast
import importlib.util
from pathlib import Path
import re
import sys
import unittest
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build
import integrate

class ContractTests(unittest.TestCase):
    def test_generated_assets_match(self):
        for name,text in build.outputs().items():
            with self.subTest(file=name): self.assertEqual((ROOT/name).read_text(),text)
    def test_all_eight_integrations_are_current(self):
        self.assertEqual(len(build.PROJECTS),8)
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
    def test_samsung_non_ui_python_ast_preserved(self):
        original=ROOT/'.local/originals'/integrate.SAMSUNG
        if not original.exists(): self.skipTest('local original snapshot unavailable')
        def logic(text):
            tree=ast.parse(text)
            tree.body=[n for n in tree.body if not (isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id in ['_STYLE','_PAGE_TEMPLATE','_AUTH_PAGE_TEMPLATE'] for x in n.targets)) and not (isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Name) and n.target.id=='_STYLE')]
            return ast.dump(tree,include_attributes=False)
        self.assertEqual(logic(original.read_text()),logic((ROOT.parent/integrate.SAMSUNG).read_text()))
    def test_bali_handlers_preserved(self):
        for name in ['pages/Login.jsx','pages/Notes.jsx','components/NoteForm.jsx']:
            rel='bali/demo-app/web/src/'+name
            original=ROOT/'.local/originals'/rel
            if not original.exists(): self.skipTest('local original snapshot unavailable')
            a=original.read_text();b=(ROOT.parent/rel).read_text()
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
            self.assertEqual(current.replace(line,''),original.read_text(),entry)
    def test_gimpo_script_logic_preserved(self):
        replacements={'#909399':'var(--ws-muted)', '#606266':'var(--ws-text)', '#c0c4cc':'var(--ws-muted)', '#f56c6c':'var(--ws-danger)', '#e6a23c':'var(--ws-warning)', '#67c23a':'var(--ws-success)'}
        for name in integrate.desired():
            if not name.startswith('gimpo/') or not name.endswith('.vue'): continue
            original=ROOT/'.local/originals'/name
            if not original.exists(): continue
            before=original.read_text();after=(ROOT.parent/name).read_text()
            for key,value in replacements.items(): before=before.replace(key,value)
            self.assertEqual(re.findall(r'<script[^>]*>(.*?)</script>',before,re.S),re.findall(r'<script[^>]*>(.*?)</script>',after,re.S),name)
    def test_application_tracked_changes_stay_in_authorized_scope(self):
        import subprocess
        approved=set(integrate.desired())|{'pangyo/docs/CHANGELOG.md','bali/demo-app/k8s/web/deployment.yaml','canggu/deploy/k8s/kustomization.yaml','gimpo/deploy/deployment.yaml','samsung/operator/deploy/k8s/20-dashboard.yaml','seongnam/deploy/overlays/prod/kustomization.yaml','seoul/apps/k8s-cluster-monitor/deploy/k8s/08-deployment.yaml','tashkent/3d-model-factory/portal/k8s/portal.yaml'}
        for project in build.PROJECTS:
            base=ROOT.parent/project
            result=subprocess.run(['git','-c','safe.directory='+str(base),'-C',str(base),'diff','--name-only'],capture_output=True,text=True,check=True)
            changed={project+'/'+line for line in result.stdout.splitlines()}
            self.assertFalse(changed-approved,project+' changed outside web scope')
