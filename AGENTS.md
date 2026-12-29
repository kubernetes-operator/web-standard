# Web Standard Project

## Goal
Maintain one framework-independent UI design standard for web applications under /ai.

## Supported applications
bali, canggu, gimpo, samsung, seongnam, seoul, tashkent.

Explicit exclusion: /ai/pangyo. Do not modify, build, publish, push or deploy it. Preserve any prior pending changes.
Skip components without a web UI.

## Rules
1. Preserve application functionality, API contracts, storage, authentication and infrastructure.
2. Other repositories may be changed only within the user-authorized platform scope. The current goal additionally authorizes account creation, page authorization and password confirmation with server-side enforcement; preserve existing contracts and add migrations for additive persistence changes. The current session authorizes the seven applications above.
3. Keep shared source in src/, library mappings in integrations/element-plus/, and project bridges in integrations/projects/.
4. Support system, Light and Dark themes. Keep geometry-sensitive editor and mobile behavior local.
5. Build generated assets with python3 scripts/build.py; do not edit dist or vendored copies manually.
6. Use scripts/integrate.py --check to inspect, --apply only for the authorized web scope.
7. Never read or modify credentials, env files or production data. The user has now authorized production deployment of the web changes; preserve runtime settings and data volumes.
8. Validate scope, build, component behavior, themes, mobile and existing application regressions.
9. Production deployment is authorized in this session, including scoped GitOps commits/pushes and web image publication. Preserve unrelated changes.
10. Record validation limitations and changed files.


<!-- ai-standard:2026-12-22 -->
## 공통 개발 표준 및 후속 작업 (2026-12-22)

경로는 /ai/web-standard이다. 과거 문서의 초기화·배포 절차와 차이가 있으면 아래 내용을 신규 개발 목표로 삼되 기존 운영 설정은 유지한다. 상세 기준은 /ai/DEVELOPMENT-STANDARD.md, 조사 근거는 /ai/PROJECT-GAP-ANALYSIS.md를 참조한다.

- 개발 파일은 /ai 아래 해당 프로젝트의 기존 경로에서 관리한다. 별칭·remote를 대조해 중복 체크아웃을 만들지 않는다.
- Kubernetes 배포 단위에 Helm Chart와 환경별 values를 제공한다. 추가 구성과 일반 앱은 Argo CD로 관리하고 Chart·values·Application·ApplicationSet 등 배포 원본은 Gitea에서 버전 관리한다.
- 접근이 제한된 초기 설정 환경에서만 신규 로컬 관리자를 공통 초기 정책에 따라 생성한다. 기존 계정·비밀번호를 재설정하지 않는다. 최초 로그인 시 변경을 강제하고 완료 전 일반 화면 및 업무 API를 서버에서 차단한다. 외부 IdP 전용 서비스에 별도 로컬 계정을 만들지 않는다.
- 웹은 /ai/web-standard의 메뉴·로그인·로그아웃·계정 관리·비밀번호 변경·테마를 재사용한다. 공통 기능을 개별 구현하거나 생성물을 직접 수정하지 않는다.
- 실제 인증정보는 문서·소스·로그·values에 남기지 않는다. 기존 이력과 보안 제약을 유지한다. 이 표준은 배포나 계정 변경의 실행 승인이 아니다.

### 현재 구현과 미완료 작업

웹 서비스 공통 UI·계정 연동 기준 — 공통 메뉴·로그인·테마, 계정·페이지 권한 어댑터와 프로젝트별 CSS. 공통 디자인에서 서버 권한·계정 연동, 배포 증거와 매뉴얼로 확대.

Helm 해당 없음 · Argo CD 해당 없음 · Gitea 해당 없음 · 최초 로그인 변경 강제 구현 · Web Standard 적용 완료

- [x] 공통 변경 전용 화면과 서버 거부 응답 계약을 정의하고 Python·Node 소비자 테스트를 추가한다. 생성물 직접 편집은 금지한다.
- [x] 신규 로컬 계정의 변경 의무, 변경 전 접근 차단, 변경 후 재로그인을 격리 환경에서 검증했다.
<!-- /ai-standard -->
