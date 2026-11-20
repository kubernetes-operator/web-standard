"""승인된 웹 UI 파일만 연결. 기본값은 검사이며 --apply로만 변경한다.
원본 백업은 .local/originals/에 한 번 저장한다. 배포/계정/API는 다루지 않는다.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys
ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from build import PROJECTS
from scope import assert_projects
CLIENTS = {
 'bali': ('bali/demo-app/web/src/web-standard.css', 'bali/demo-app/web/public/index.html', 'bali/demo-app/web/src/index.js'),
 'canggu': ('canggu/web/src/web-standard.css', 'canggu/web/index.html', 'canggu/web/src/main.tsx'),
 'gimpo': ('gimpo/frontend/src/web-standard.css', 'gimpo/frontend/index.html', 'gimpo/frontend/src/main.ts'),
 'seoul': ('seoul/apps/k8s-cluster-monitor/frontend/static/css/web-standard.css', 'seoul/apps/k8s-cluster-monitor/frontend/static/index.html', None),
 'seongnam': ('seongnam/dashboard/css/web-standard.css', 'seongnam/dashboard/index.html', None),
 'tashkent': ('tashkent/3d-model-factory/portal/app/static/web-standard.css', 'tashkent/3d-model-factory/portal/app/templates/base.html', None),
}
SAMSUNG = 'samsung/operator/k8s_traffic_operator/dashboard/app.py'

def root_class(text, name):
    pattern = r'<html\b([^>]*)>'
    def replace(match):
        attrs = match.group(1)
        classes = 'ws-app ws-project-' + name
        old = re.search(r'class="([^"]*)"', attrs)
        if old:
            items = old.group(1).split()
            items += [c for c in classes.split() if c not in items]
            attrs = attrs[:old.start()] + 'class="' + ' '.join(items) + '"' + attrs[old.end():]
        else: attrs += ' class="' + classes + '"'
        return '<html' + attrs + '>'
    return re.sub(pattern, replace, text)

def desired():
    edits = {}
    for name,(css,html,entry) in CLIENTS.items():
        edits[css] = (ROOT / ('dist/projects/' + name + '.css')).read_text()
        text = root_class((WORKSPACE / html).read_text(), name)
        if not entry:
            url = '/static/web-standard.css?v=0.4.0' if name == 'tashkent' else 'css/web-standard.css?v=0.4.0'
            tag = '<link rel="stylesheet" href="' + url + '" data-web-standard="0.4.0">'
            text = re.sub(r'\n?\s*<link[^>]*data-web-standard="[^"]*"[^>]*>', '', text)
            text = text.replace('</head>', '  ' + tag + '\n</head>')
            if name == 'tashkent' and 'name="viewport"' not in text:
                text = text.replace('<head>', '<head>\n  <meta name="viewport" content="width=device-width, initial-scale=1">')
        edits[html] = text
        if entry:
            text = (WORKSPACE / entry).read_text()
            path = './ui/web-standard.css' if name == 'pangyo' else './web-standard.css'
            line = "import '" + path + "';"
            if 'import '+repr(path) not in text and 'import "'+path+'"' not in text:
                matches = list(re.finditer(r'^import [\'\"][^\'\"]+\.css[\'\"];?$', text, re.M))
                if not matches: raise ValueError('No stylesheet import in ' + entry)
                end = matches[-1].end()
                text = text[:end] + '\n' + line + text[end:]
            edits[entry] = text
    # 표시용 인라인 값만 토큰화. 컴포넌트 이벤트/요청/조건문은 변경하지 않는다.
    replacements = {
      '#F7F6F3':'var(--ws-bg)', '#FFFFFF':'var(--ws-panel)', '#E4E2DC':'var(--ws-border)',
      '#2563EB':'var(--ws-accent)', '#6B6966':'var(--ws-muted)', '#DC2626':'var(--ws-danger)',
      '#FEF2F2':'var(--ws-danger-bg)', '#FECACA':'var(--ws-danger-border)', '#FAFAF8':'var(--ws-panel)',
      '#1A1917':'var(--ws-text)', "'Inter', -apple-system, sans-serif":'var(--ws-font)',
    }
    for file in ['bali/demo-app/web/src/pages/Login.jsx', 'bali/demo-app/web/src/pages/Notes.jsx', 'bali/demo-app/web/src/components/NoteForm.jsx']:
        text = (WORKSPACE / file).read_text()
        for before,after in replacements.items(): text = text.replace(before, after)
        # 흰색 로고/버튼 텍스트는 테마별 강조색 대비 토큰을 사용한다.
        text = text.replace('color: "#fff"', 'color: "var(--ws-on-accent)"')
        text = text.replace('outline: "none"', 'outlineOffset: "2px"')
        edits[file] = text
    # 외부 글꼴 로딩 의존성을 제거하고 공통 로컬 폰트 스택 사용.
    file = 'bali/demo-app/web/src/index.css'
    text = (WORKSPACE / file).read_text()
    text = re.sub(r"^@import url\('https://fonts.googleapis.com/[^\n]+\n", '', text, flags=re.M)
    edits[file] = text
    file = 'gimpo/frontend/src/layout/DashboardLayout.vue'
    text = (WORKSPACE / file).read_text()
    text = text.replace('style="background: #1f2d3d"', '')
    text = text.replace('style="color: #fff; padding: 18px 16px; font-size: 18px; font-weight: 600"', 'class="ws-brand" style="padding: 18px 16px; font-size: 18px; font-weight: 600"')
    text = text.replace('style="font-size: 12px; color: #8fa4b8; font-weight: 400"', 'class="ws-brand-subtitle" style="font-size: 12px; font-weight: 400"')
    for line in ['        background-color="#1f2d3d"\n','        text-color="#c0ccda"\n','        active-text-color="#ffd04b"\n']: text = text.replace(line, '')
    text = text.replace('; border-bottom: 1px solid #ebeef5', '').replace(' style="background: #f5f7fa"', '')
    edits[file] = text
    # Vue 화면의 색상 리터럴만 변경한다. 조건/메서드/이벤트는 보존한다.
    colors = {'#909399':'var(--ws-muted)', '#606266':'var(--ws-text)', '#c0c4cc':'var(--ws-muted)', '#f56c6c':'var(--ws-danger)', '#e6a23c':'var(--ws-warning)', '#67c23a':'var(--ws-success)'}
    for path in sorted((WORKSPACE / 'gimpo/frontend/src').rglob('*.vue')):
        original = path.read_text(); text = original
        for before,after in colors.items(): text = text.replace(before, after)
        name = str(path.relative_to(WORKSPACE))
        if text != original or name in ['gimpo/frontend/src/components/'+x for x in ['CronBuilder.vue','ScheduleHistoryDialog.vue','ScheduleEditDialog.vue']] or any(after in original for after in colors.values()):
            edits[name] = text
    # 기존 로그인 필드의 레이블 연결만 보완한다.
    name = 'seongnam/dashboard/index.html'
    text = edits[name].replace('<label class="muted">사용자명</label>', '<label class="muted" for="login-username">사용자명</label>').replace('<label class="muted">비밀번호</label>', '<label class="muted" for="login-password">비밀번호</label>')
    edits[name] = text
    # Python은 HTML 생성만 변경한다. 기존 인증/라우트/쿼리/데이터 처리는 보존한다.
    text = root_class((WORKSPACE / SAMSUNG).read_text(), 'samsung')
    start = '# BEGIN WEB STANDARD GENERATED UI\n'
    end = '# END WEB STANDARD GENERATED UI\n'
    text = re.sub(re.escape(start)+'.*?'+re.escape(end)+r'\n?', '', text, flags=re.S)
    css = (ROOT / 'dist/projects/samsung.css').read_text()
    block = start + '_STYLE += """\n' + css + '"""\n' + end
    text = text.replace('_PAGE_TEMPLATE =', block + '\n_PAGE_TEMPLATE =', 1)
    edits[SAMSUNG] = text
    # 인증 UI의 표현 동작만 추가한다. 각 앱의 기존 이벤트/API를 호출한다.
    auth = (ROOT / 'dist/theme.js').read_text() + '\n' + (ROOT / 'dist/auth.js').read_text() + '\n' + (ROOT / 'dist/shell.js').read_text() + '\n' + (ROOT / 'dist/settings.js').read_text()
    entries = {'bali': ('bali/demo-app/web/src/index.js', 'bali/demo-app/web/src/web-standard-auth.js', './web-standard-auth.js'), 'canggu': ('canggu/web/src/main.tsx', 'canggu/web/src/web-standard-auth.js', './web-standard-auth.js'), 'gimpo': ('gimpo/frontend/src/main.ts', 'gimpo/frontend/src/web-standard-auth.js', './web-standard-auth.js')}
    for name,(entry,target,module) in entries.items():
        edits[target] = auth
        text = edits[entry]
        line = "import '"+module+"';"
        if line not in text: text = text.replace("import './ui/web-standard.css';" if name=='pangyo' else "import './web-standard.css';", ("import './ui/web-standard.css';" if name=='pangyo' else "import './web-standard.css';")+'\n'+line)
        edits[entry] = text
    for name,target,html,url in [('seoul','seoul/apps/k8s-cluster-monitor/frontend/static/js/web-standard-auth.js','seoul/apps/k8s-cluster-monitor/frontend/static/index.html','js/web-standard-auth.js'),('seongnam','seongnam/dashboard/web-standard-auth.js','seongnam/dashboard/index.html','web-standard-auth.js')]:
        edits[target]=auth
        text=re.sub(r'<script data-ws-auth[^>]*>.*?</script>\s*','',edits[html],flags=re.S)
        edits[html]=text.replace('</body>','<script data-ws-auth src="'+url+'?v=0.4.0" defer></script>\n</body>')
    text=re.sub(r'<script data-ws-auth>.*?</script>\s*','',edits[SAMSUNG],flags=re.S)
    escaped=auth.replace(chr(92),chr(92)*2).replace('{','{{').replace('}','}}')
    edits[SAMSUNG]=text.replace('</body>','<script data-ws-auth>'+escaped+'</script>\n</body>')
    target='tashkent/3d-model-factory/portal/app/static/web-standard-ui.js'
    edits[target]=auth
    html='tashkent/3d-model-factory/portal/app/templates/base.html'
    text=re.sub(r'<script data-ws-auth[^>]*>.*?</script>\s*','',edits[html],flags=re.S)
    edits[html]=text.replace('</body>','<script data-ws-auth src="/static/web-standard-ui.js?v=0.4.0" defer></script>\n</body>')
    assert_projects({name.split('/',1)[0] for name in edits})
    return edits

def run(apply=False):
    bad = []; changed = []
    for name,text in desired().items():
        path = WORKSPACE / name
        if path.exists() and path.read_text() == text: continue
        if not apply: bad.append(name); continue
        backup = ROOT / '.local/originals' / name
        if path.exists() and not backup.exists():
            backup.parent.mkdir(parents=True, exist_ok=True); backup.write_bytes(path.read_bytes())
        path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text); changed.append(name)
    if bad: raise SystemExit('NEEDS INTEGRATION:\n' + '\n'.join(bad))
    if apply:
        files = desired()
        manifest = {'version':'0.4.0', 'scope':'web presentation only; no API/storage/auth/deployment changes', 'files':{name:hashlib.sha256(text.encode()).hexdigest() for name,text in files.items()}}
        (ROOT / 'docs/integration-manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print('OK: '+str(len(changed))+' web files updated' if apply else 'OK: all 7 project integrations match')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(); group=parser.add_mutually_exclusive_group(); group.add_argument('--apply', action='store_true'); group.add_argument('--check', action='store_true'); args=parser.parse_args(); run(args.apply)
