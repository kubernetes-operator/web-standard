#!/usr/bin/env bash
# Run on the development host with the existing local images. No network or published ports.
set -euo pipefail
cd /ai/web-standard
suite=tests/first_login_services
case "${1:-all}" in
  all|api)
docker run --rm --pull=never --network none --read-only --tmpfs /tmp:rw,nosuid,nodev --user 1000:1000 -e HOME=/tmp -e PYTHONPATH=/work -v /ai/bali/demo-app/api:/work:ro -w /work --entrypoint python registry.local.cloud:5000/demo-app-api:8c4ac73360ca -B -m pytest -q -p no:cacheprovider tests/test_page_access.py --disable-warnings
cat "$suite/http_fixture.py" "$suite/canggu.py" | docker run -i --rm --pull=never --network none --read-only --tmpfs /tmp:rw,nosuid,nodev --user 1000:1000 -e HOME=/tmp -e PYTHONPATH=/work -v /ai/canggu/hub:/work:ro -w /work --entrypoint python registry.local.cloud:5000/canggu/hub:7371e8243124 -B -
cd /ai/web-standard
node - <<'JS'
const fs=require('fs'),mod=require('module'),path=require('path')
const file=path.resolve('tests/gimpo-auth.cjs')
const m=new mod(file,module)
m.filename=file
m.paths=mod._nodeModulePaths(path.dirname(file))
const code=fs.readFileSync(file,'utf8').replace("path.resolve(__dirname,'../dist/server',input)","path.resolve(__dirname,'../../gimpo/backend/src/access',output)")
m._compile(code,file)
JS

cat "$suite/http_fixture.py" "$suite/samsung.py" | docker run -i --rm --pull=never --network none --read-only --tmpfs /tmp:rw,nosuid,nodev --user 1000:1000 -e HOME=/tmp -e PYTHONPATH=/work -v /ai/samsung/operator:/work:ro -w /work --entrypoint python registry.local.cloud:5000/traffic-policy-dashboard:7371e8243124 -B -
cat "$suite/http_fixture.py" "$suite/seoul.py" | docker run -i --rm --pull=never --network none --read-only --tmpfs /tmp:rw,nosuid,nodev --user 1000:1000 -e HOME=/tmp -e PYTHONPATH=/work -v /ai/seoul/apps/k8s-cluster-monitor/backend:/work:ro -w /work --entrypoint python registry.local.cloud:5000/k8s-cluster-monitor:v0.4.2 -B -
(
set -e
pgid=$(docker run -d --rm --pull=never --network none --tmpfs /var/lib/postgresql/data:rw,size=256m -e POSTGRES_HOST_AUTH_METHOD=trust postgres:16 -c listen_addresses=127.0.0.1)
trap 'docker stop -t 2 "$pgid" >/dev/null' EXIT
for i in {1..16}; do
if docker exec "$pgid" pg_isready -h 127.0.0.1 -U postgres >/dev/null; then break; fi
sleep 0.3
done
docker exec "$pgid" pg_isready -h 127.0.0.1 -U postgres

cat "$suite/http_fixture.py" "$suite/seongnam.py" | docker run -i --rm --pull=never --network container:"$pgid" --read-only --tmpfs /tmp:rw,nosuid,nodev --user 1000:1000 -e HOME=/tmp -e PYTHONPATH=/work -v /ai/seongnam/src:/work:ro -w /work --entrypoint python registry.local.cloud:5000/os-monitor/api:ws040-db12912246bf -B -
)
;;
  screen) ;;
  *) exit 2;;
esac
if [[ ${1:-all} != api ]]; then
docker run --rm -i --pull=never --network none --read-only --tmpfs /tmp:rw,nosuid,nodev --user 1000:1000 -e HOME=/tmp -v /ai/web-standard/src/behaviors/first-login.js:/fixtures/common.js:ro -v /ai/web-standard/dist/web-standard.css:/fixtures/style.css:ro -v /ai/bali/demo-app/web/src/components/PlatformGate.jsx:/fixtures/bali.jsx:ro -v /ai/bali/demo-app/web/src/first-login.js:/fixtures/bali-gate.js:ro -v /ai/canggu/web/src/App.tsx:/fixtures/canggu.tsx:ro -v /ai/canggu/web/src/first-login.js:/fixtures/canggu-gate.js:ro -v /ai/samsung/operator/k8s_traffic_operator/dashboard/first_login.py:/fixtures/samsung.py:ro -v /ai/seoul/apps/k8s-cluster-monitor/frontend/static/js/app.js:/fixtures/seoul.js:ro -v /ai/seoul/apps/k8s-cluster-monitor/frontend/static/js/first-login.js:/fixtures/seoul-gate.js:ro -v /ai/seongnam/dashboard/app.js:/fixtures/seongnam.js:ro -v /ai/seongnam/dashboard/first-login.js:/fixtures/seongnam-gate.js:ro --entrypoint python mcr.microsoft.com/playwright/python:v1.48.0-jammy -B - < "$suite/screen.py"
docker run --rm -i --pull=never --network none --read-only --tmpfs /tmp:rw,nosuid,nodev --user 1000:1000 -e HOME=/tmp -v /ai/web-standard/dist:/dist:ro -v /ai/gimpo/backend/src/access/login-template.json:/dist/server/gimpo-login.json:ro --entrypoint python mcr.microsoft.com/playwright/python:v1.48.0-jammy -B - < tests/first_login_browser.py
fi
