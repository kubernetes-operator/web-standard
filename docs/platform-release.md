# 공통 플랫폼 0.4.0 운영 배포 기록

배포 기준: 공통 소스 커밋 `7371e8243124`. 대상은 bali/canggu/gimpo/samsung/seongnam/seoul/tashkent 7개이며 pangyo는 제외했다.

## 구현과 검증

- 공통 CI, 로그인 카드, 64px 상단·248px 왼쪽 메뉴, 모바일 drawer, system/Light/Dark 테마와 공통 개인 설정·사용자 관리 UI를 적용했다.
- 비밀번호 변경은 현재 비밀번호와 새 비밀번호 두 번 일치를 서버에서 검사한다. 계정 생성·역할·페이지 권한은 네이티브 저장소와 서버 검사를 사용하며 기존 계정/업무 API를 보존한다.
- gimpo/tashkent는 최초 한 번 Canggu 현재 관리자 확인 후 독립 관리자 계정을 생성한다. 실제 계정 생성은 사용자가 등록 화면에서 수행한다.
- 현재 운영 digest를 기반으로 9개 이미지를 빌드·게시했다. 별도 기능이 추가된 Canggu 0.1.33, Seoul 0.4.1을 기반으로 보존했다. 각 서비스의 선언된 replica 수만큼 Ready를 확인했다.
- GitOps 5개 모두 해당 소스 커밋으로 Synced/Healthy. Bali/Tashkent는 기존 직접 배포 방식과 소스 매니페스트를 함께 갱신했다.
- 운영 7개 × Light 1440px/Dark 375px = 14개 실제 화면에서 HTTP200, 공통 로그인 폭420/335px, 테마·폰트·정적 자산·브라우저 오류 검사를 통과했다. 스크린샷은 `.local/validation/live/`에 있다.
- 운영 7개 계정 API가 고정 무효 토큰/익명 세션을 401로 거부함을 확인했다. Seongnam의 빈 Bearer 헤더는 기존 런타임의 HTTPBearer가 403으로 거부하며 무효 토큰은 401이다.
- gimpo/tashkent pod에서 Canggu 검증 서버 연결 및 익명 401 거부를 확인했다. 실제 자격증명은 사용하거나 읽지 않았다.
- 공통 생성물/연동/범위/기존 업무 계약 검사 30개 통과. Light/Dark × PC/모바일 28개 로컬 화면 회귀와 실제 API를 사용하는 bali/gimpo/samsung/tashkent 브라우저 흐름 검증 통과.
- 서버 회귀: Canggu71, Seoul49, Samsung274, Bali PostgreSQL58, Tashkent PostgreSQL13/SQLite13, Gimpo12, Seongnam 별도 PostgreSQL10개 통과. 최종 gimpo/samsung 이미지 자체의 인증·권한·비밀번호 HTTP 검사도 통과했다.
- 커밋 후 회귀 비교 기준이 HEAD를 따라 움직이던 테스트를 고정된 이전 SHA(`tests/contract-baselines.json`)로 바로잡았다. 검사 강도를 낮추지 않았다.

## 운영 확인 주소

| 서비스 | 주소 | 소스 커밋 |
|---|---|---|
| bali | https://test2.studiobasa.com/demo-app/ | `e70acf74632f` |
| canggu | https://test2.studiobasa.com/operating/ | `f42ba2013a30` |
| gimpo | https://test2.studiobasa.com/velero/ | `deac0145ff85` |
| samsung | https://test2.studiobasa.com/traffic-dashboard/ | `d5656aab9185` |
| seongnam | https://test2.studiobasa.com/osmonitoring/ | `50e6aa5a22b3` |
| seoul | https://test2.studiobasa.com/k8stest/ | `3fa097f5f9bd` |
| tashkent | http://192.168.77.101:30083/ | `a1e63b58b900` |

Gimpo/Tashkent에 처음 접속하면 최초 관리자 등록 화면이 나타난다. Canggu 관리자 정보는 확인 용도로만 사용하고 해당 서비스에서 사용할 별도 관리자 아이디/비밀번호를 입력한다. 기존 계정이 있는 5개 서비스는 기존 계정으로 로그인한다.

## 이미지와 변경 파일

모든 최종 이미지 태그는 `7371e8243124`이다. 개별 base digest/파일 SHA256/배포 결과는 `.local/platform-release/release.json` 및 `deployment-results.json`에 기록되어 있다. collector/agent 및 기존 데이터 볼륨은 배포 대상에서 제외했다. Gimpo만 계정 전용 PVC와 단일 writer Recreate 설정을 추가했다.

### bali

- `demo-app/api/core/page_policy.py`
- `demo-app/api/core/web_access.py`
- `demo-app/api/dependencies.py`
- `demo-app/api/main.py`
- `demo-app/api/models/schemas.py`
- `demo-app/api/routers/auth.py`
- `demo-app/api/tests/test_api.py`
- `demo-app/api/tests/test_page_access.py`
- `demo-app/k8s/api/deployment.yaml`
- `demo-app/k8s/web/deployment.yaml`
- `demo-app/web/src/App.jsx`
- `demo-app/web/src/components/PlatformGate.jsx`
- `demo-app/web/src/index.js`
- `demo-app/web/src/pages/Notes.jsx`
- `demo-app/web/src/web-standard-auth.js`
- `demo-app/web/src/web-standard.css`

### canggu

- `deploy/k8s/kustomization.yaml`
- `hub/app/agentlink/manager.py`
- `hub/app/api/auth.py`
- `hub/app/api/live.py`
- `hub/app/core/auth.py`
- `hub/app/core/page_policy.py`
- `hub/app/db/crud.py`
- `hub/app/db/models.py`
- `hub/tests/test_page_permissions.py`
- `web/src/web-standard-auth.js`
- `web/src/web-standard.css`

### gimpo

- `.gitignore`
- `backend/src/access/login-template.json`
- `backend/src/access/page-catalog.json`
- `backend/src/access/web_access.ts`
- `backend/src/routes/health.ts`
- `backend/src/routes/overview.ts`
- `backend/src/server.ts`
- `deploy/deployment.yaml`
- `deploy/kustomization.yaml`
- `deploy/web-accounts.yaml`
- `frontend/index.html`
- `frontend/public/ws-login.css`
- `frontend/public/ws-theme.js`
- `frontend/src/api/client.ts`
- `frontend/src/layout/DashboardLayout.vue`
- `frontend/src/main.ts`
- `frontend/src/router.ts`
- `frontend/src/views/BackupsView.vue`
- `frontend/src/views/HealthView.vue`
- `frontend/src/views/OverviewView.vue`
- `frontend/src/views/RestoresView.vue`
- `frontend/src/views/SchedulesView.vue`
- `frontend/src/views/SettingsView.vue`
- `frontend/src/views/StorageView.vue`
- `frontend/src/web-access.ts`
- `frontend/src/web-standard-auth.js`
- `frontend/src/web-standard.css`

### samsung

- `operator/deploy/k8s/20-dashboard.yaml`
- `operator/k8s_traffic_operator/dashboard/accounts.py`
- `operator/k8s_traffic_operator/dashboard/app.py`
- `operator/k8s_traffic_operator/dashboard/auth.py`
- `operator/k8s_traffic_operator/dashboard/page_policy.py`
- `operator/tests/test_web_accounts.py`

### seongnam

- `dashboard/app.js`
- `dashboard/css/web-standard.css`
- `dashboard/index.html`
- `dashboard/web-standard-auth.js`
- `deploy/overlays/prod/kustomization.yaml`
- `src/api/access.py`
- `src/api/dependencies.py`
- `src/api/page_policy.py`
- `src/api/routers/auth.py`
- `tests/unit/test_page_access.py`

### seoul

- `apps/k8s-cluster-monitor/deploy/k8s/08-deployment.yaml`

### tashkent

- `3d-model-factory/portal/app/bootstrap.py`
- `3d-model-factory/portal/app/main.py`
- `3d-model-factory/portal/app/page_policy.py`
- `3d-model-factory/portal/app/static/web-standard-theme.js`
- `3d-model-factory/portal/app/static/web-standard-ui.js`
- `3d-model-factory/portal/app/static/web-standard.css`
- `3d-model-factory/portal/app/templates/base.html`
- `3d-model-factory/portal/app/templates/settings.html`
- `3d-model-factory/portal/app/web_access.py`
- `3d-model-factory/portal/app/web_login.html`
- `3d-model-factory/portal/k8s/portal.yaml`

## 검증 한계와 보존 사항

- 운영 계정으로 로그인하거나 운영 업무 데이터를 생성·수정하는 검사는 수행하지 않았다. 실제 인증/계정/권한/비밀번호 흐름은 임시 DB·계정 및 격리된 HTTP 서버/최종 이미지에서 검증했다. 클러스터 변경 작업은 fixture로 대체했다.
- Seongnam 전체 단위 테스트의 기존 실패 2건(test_clusters_with_auth, test_insufficient_data)은 원본 코드에서도 재현한 별도 문제다. 이번 변경의 PostgreSQL 계정/권한 검사는 10개 모두 통과했다.
- Pangyo의 기존 보류 변경 해시 보존 검사를 통과했다. Samsung의 기존 `.claude/ralph-loop.local.md`는 커밋하지 않고 보존했다.
- 운영 비밀번호/환경 파일/생산 데이터를 읽지 않았다. 런타임 설정과 기존 볼륨을 보존했다.
