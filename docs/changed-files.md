# 변경 파일 목록

공통 프로젝트는 README의 새 구조를 따르며, 앱별 변경은 아래 웹 표현 파일에 한정한다.

## bali

- `/ai/bali/demo-app/web/src/web-standard.css`
- `/ai/bali/demo-app/web/public/index.html`
- `/ai/bali/demo-app/web/src/index.js`
- `/ai/bali/demo-app/web/src/pages/Login.jsx`
- `/ai/bali/demo-app/web/src/pages/Notes.jsx`
- `/ai/bali/demo-app/web/src/components/NoteForm.jsx`
- `/ai/bali/demo-app/web/src/index.css`

## canggu

- `/ai/canggu/web/src/web-standard.css`
- `/ai/canggu/web/index.html`
- `/ai/canggu/web/src/main.tsx`

## gimpo

- `/ai/gimpo/frontend/src/web-standard.css`
- `/ai/gimpo/frontend/index.html`
- `/ai/gimpo/frontend/src/main.ts`
- `/ai/gimpo/frontend/src/layout/DashboardLayout.vue`
- `/ai/gimpo/frontend/src/components/CronBuilder.vue`
- `/ai/gimpo/frontend/src/components/ScheduleEditDialog.vue`
- `/ai/gimpo/frontend/src/components/ScheduleHistoryDialog.vue`
- `/ai/gimpo/frontend/src/views/BackupsView.vue`
- `/ai/gimpo/frontend/src/views/HealthView.vue`
- `/ai/gimpo/frontend/src/views/OverviewView.vue`
- `/ai/gimpo/frontend/src/views/SchedulesView.vue`

## pangyo

- `/ai/pangyo/apps/web/src/ui/web-standard.css`
- `/ai/pangyo/apps/web/index.html`
- `/ai/pangyo/apps/web/src/main.ts`

## samsung

- `/ai/samsung/operator/k8s_traffic_operator/dashboard/app.py`

## seongnam

- `/ai/seongnam/dashboard/css/web-standard.css`
- `/ai/seongnam/dashboard/index.html`

## seoul

- `/ai/seoul/apps/k8s-cluster-monitor/frontend/static/css/web-standard.css`
- `/ai/seoul/apps/k8s-cluster-monitor/frontend/static/index.html`

## tashkent

- `/ai/tashkent/3d-model-factory/portal/app/static/web-standard.css`
- `/ai/tashkent/3d-model-factory/portal/app/templates/base.html`

추가 문서: `/ai/pangyo/docs/CHANGELOG.md`.
기존 사용자 파일 `/ai/samsung/.claude/ralph-loop.local.md`는 수정하지 않았다.
원래 `/ai/web-*.csv/txt`는 보존했고 조사본을 `docs/research/`에 복사했다.

## 후속 운영 배포

웹 이미지 참조만 변경한 배포 파일:

- `/ai/bali/demo-app/k8s/web/deployment.yaml`
- `/ai/canggu/deploy/k8s/kustomization.yaml`
- `/ai/gimpo/deploy/deployment.yaml`
- `/ai/samsung/operator/deploy/k8s/20-dashboard.yaml`
- `/ai/seongnam/deploy/overlays/prod/kustomization.yaml`
- `/ai/seoul/apps/k8s-cluster-monitor/deploy/k8s/08-deployment.yaml`
- `/ai/tashkent/3d-model-factory/portal/k8s/portal.yaml`

공통 배포 도구와 실제 결과는 `scripts/release-web.py`, `scripts/deploy-web.py`, `docs/deployment.md`, `docs/production-release.json`에 기록했다.
