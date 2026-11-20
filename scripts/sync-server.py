"""승인된 서버 표현/권한 어댑터의 생성 파일만 동기화한다."""
from pathlib import Path
import argparse
from scope import assert_projects
ROOT=Path(__file__).resolve().parents[1]
TARGETS={'gimpo/backend/src/access/web_access.ts':'dist/server/node_auth.ts','gimpo/backend/src/access/page-catalog.json':'dist/server/page-catalog.json','gimpo/backend/src/access/login-template.json':'dist/server/gimpo-login.json','gimpo/frontend/public/ws-login.css':'dist/projects/gimpo.css','gimpo/frontend/public/ws-theme.js':'dist/theme.js','samsung/operator/k8s_traffic_operator/dashboard/page_policy.py':'dist/server/page_policy.py','bali/demo-app/api/core/page_policy.py':'dist/server/page_policy.py','tashkent/3d-model-factory/portal/app/web_access.py':'dist/server/sql_auth.py','tashkent/3d-model-factory/portal/app/bootstrap.py':'dist/server/bootstrap.py','tashkent/3d-model-factory/portal/app/page_policy.py':'dist/server/page_policy.py','tashkent/3d-model-factory/portal/app/web_login.html':'dist/server/web_login.html','tashkent/3d-model-factory/portal/app/static/web-standard-theme.js':'dist/theme.js','seongnam/src/api/page_policy.py':'dist/server/page_policy.py','canggu/hub/app/core/page_policy.py':'dist/server/page_policy.py','seoul/apps/k8s-cluster-monitor/backend/app/page_policy.py':'dist/server/page_policy.py'}
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    assert_projects(name.split('/',1)[0] for name in TARGETS)
    for target,source in TARGETS.items():
        path=ROOT.parent/target;text=(ROOT/source).read_text()
        if args.apply:path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text)
        elif not path.exists() or path.read_text()!=text:raise SystemExit('STALE server policy: '+target)
    print('OK: server policy adapters match')
