# Web Standard 기술·유지보수 설명서

버전 0.4.0 · 작성 2026-11-23. 이 문서는 저장소의 실제 스크립트와 2026-11-22 배포 기록을 기준으로 한다. 서비스별 업무 API 전체 명세는 각 서비스 저장소를 따른다.

## 1. 설계 범위

기존 프레임워크를 교체하지 않고 공통 CSS·동작·설정 계약을 연결한다. 서비스의 인증 체계와 DB를 하나로 합치지 않는다. UI 일관성과 서버의 접근 검사를 동시에 제공한다.

범위의 단일 정의는 `scripts/scope.py`의 `PROJECTS`이다. 대상은 bali/canggu/gimpo/samsung/seongnam/seoul/tashkent이며 pangyo는 명시적 제외다. 비웹 구성요소, 수집기·에이전트, 업무 처리 로직, 운영 설정·기존 데이터 볼륨은 보존한다. 계정·페이지 권한을 위해 승인된 서버 확장과 추가 저장소만 연결한다.

## 2. 생성·연동 구조

```mermaid
flowchart LR
  A[공통 src 원본] --> B[scripts/build.py]
  C[서비스·Element Plus 매핑] --> B
  B --> D[dist CSS·JS·서버 어댑터]
  D --> E[integrate.py]
  D --> F[sync-server.py]
  E --> G[각 서비스 웹 소스]
  F --> H[각 서비스 서버 소스]
  G --> I[네이티브 빌드·회귀 검사]
  H --> I
  I --> J[현재 운영 digest 기반 릴리스]
  J --> K[GitOps 또는 기존 직접 배포]
```

### 공통 소스

| 경로 | 역할 |
|---|---|
| `src/tokens/foundation.css` | 기본 토큰 |
| `src/themes/themes.css` | Light/Dark 의미 색상 |
| `src/base/base.css` | 공통 기본 표현 |
| `src/components/` | 컴포넌트·로그인 카드 |
| `src/layouts/` | 레이아웃·고정 shell |
| `src/behaviors/theme.js` | 테마 클래스·선택 저장·같은 출처 탭 동기화 |
| `src/behaviors/auth.js` | 네이티브 로그인/계정 UI 표현 연결 |
| `src/behaviors/shell.js` | 공통 CI·상단·메뉴·모바일 drawer |
| `src/behaviors/settings.js` | 공통 개인 설정·계정/페이지 권한 Web Component |
| `src/access/page_policy.py` | 앱별 페이지 목록, 역할·페이지 정규화와 판정 |
| `src/access/bootstrap.py` | Python의 Canggu 현재 관리자 확인 |
| `src/access/sql_auth.py` | Tashkent의 부가 계정·세션 어댑터 |
| `src/access/node_auth.ts` | Gimpo의 계정 저장소·Fastify 접근 검사 |
| `src/access/web_login.html` | 최초 등록/로그인 템플릿 |

`build.py`가 원본을 결합하고 `dist/projects/<service>.css`, 공통 JS, `dist/server/`를 만든다. `dist/manifest.json`에는 생성물 SHA256을 기록한다. `css/`와 `adapters/`의 이전 공개 경로도 생성 파일이다. 원본 수정 후 재생성하며 산출물·서비스 복사본을 직접 수정하지 않는다.

`integrate.py`는 프로젝트별 CSS와 JS 진입점/HTML을 연결한다. React/Vue는 네이티브 진입점, 정적 페이지는 script/link, 삼성은 Python HTML 템플릿에 연결한다. `sync-server.py`는 지정한 서버 정책·로그인 생성물만 복사한다. 이 두 도구가 모든 네이티브 서버 구현을 자동 작성하는 것은 아니다. 서비스별 인증 라우트·마이그레이션·업무 접근 검사는 각 저장소 소스에 존재한다.

## 3. 공통 화면 계약

- 루트 범위: `ws-app ws-project-<service>`. 프로젝트별 bridge와 Element Plus 매핑으로 기존 스타일에 연결한다.
- 기본 치수: `--ws-header-height:64px`, `--ws-sidebar-width:248px`, 콘텐츠 여백24px. 760px 이하에서 drawer와 여백16px을 사용한다.
- 테마: `ws-theme-light`/`ws-theme-dark`, 시스템 선택에서는 CSS의 시스템 선호를 따른다. `data-ws-theme`와 `localStorage['web-standard:theme']`를 사용하며 같은 출처의 다른 탭은 storage 이벤트로 갱신한다.
- 설정: `<ws-user-settings>`의 shadow DOM과 native dialog로 스타일 충돌을 줄인다. 폭720px, 최대 화면 폭에서32px을 뺀 범위로 제한한다.
- 포커스: 닫힌 창의 원래 버튼이 숨김/inert이면 보이는 헤더로 복귀한다. Drawer Escape는 메뉴 토글로 복귀한다.
- 삼성: 업무 화면의 기존 자동 새로고침을 유지하므로 공통 설정은 기존 `/settings`로 이동해 연다.

## 4. 서비스별 어댑터와 저장소

| 서비스 | 웹/서버 구조 | 계정 연결과 보존 방식 |
|---|---|---|
| bali | React CRA / FastAPI | 기존 JWT·users·notes 보존, `web_user_access`·`web_access_state` 추가, 메모 소유권 유지 |
| canggu | React / FastAPI·SQLAlchemy | 기존 서명 토큰·역할·클러스터 범위 유지, UserPageGrant 추가, HTTP·WebSocket 권한 검사 |
| gimpo | Vue·Element Plus / Fastify | 공통 Node 어댑터, 독립 계정 파일, Cookie, 원래 Velero 라우트 앞에서 검사 |
| samsung | 서버 HTML / FastAPI | AccountStore가 기존 CredentialStore 확장, 기존 파일 필드·서명 쿠키 유지, 사용자 메타데이터 추가 |
| seongnam | 정적 ES module / FastAPI·asyncpg | 기존 users/sessions 유지, `user_access` 추가, 기존 API_BASE_URL 사용 |
| seoul | 정적 JS / FastAPI·SQLite | 기존 사용자·서버 세션 유지, `user_access` 추가, 데이터 조회도 허용 도메인으로 제한 |
| tashkent | Jinja / FastAPI·SQLAlchemy | 기존 업무 DB에 `ws_ui_users`·`ws_ui_sessions`·`ws_ui_initialized` 추가 |

Bali/Seongnam/Seoul은 기존 쓰기 기능을 보존하도록 이전 계정의 관리자 호환 매핑을 사용한다. 새 계정은 선택한 역할과 명시적 페이지 목록으로 생성한다. Canggu의 네이티브 역할·scope는 별도로 유지한다. 새로운 계정을 추가할 때 기존 계정 해시를 재작성하지 않는다.

### Gimpo 영속성

`WEB_ACCESS_STORE`는 계정 파일 경로이며 운영에서는 `/var/lib/web-accounts/accounts.json`이다. 계정과 세션 메타데이터를 PBKDF2 해시·세션 토큰 해시로 저장한다. 임시 파일 쓰기→파일 fsync→rename을 사용하고 저장 실패 시 메모리 상태를 되돌린다. 시작 시 별도 쓰기 검사용 파일로 저장 가능 여부를 확인한다.

NFS StorageClass에 맞춰 SQLite WAL을 사용하지 않는다. 파일 저장소는 **단일 writer 전제**로 `replicas=1`과 `Recreate`를 함께 유지한다. PVC `gimpo-web-accounts`는 계정 전용이고 Argo prune 제외 주석이 있다. ReadWriteOnce만으로 여러 프로세스의 동시 쓰기를 해결한다고 가정하지 않는다. 다중 replica가 필요하면 서버 저장소부터 재설계한다.

## 5. 계정·권한 계약

공통 세션 응답은 다음 필드를 사용한다.

```json
{
  "username": "example-user",
  "role": "viewer",
  "pages": ["settings"],
  "availablePages": {"settings": "개인 설정"},
  "canManageUsers": false,
  "passwordMinLength": 8
}
```

이는 형식 예시이며 최소 길이와 페이지 목록은 서비스별로 다르다. 삼성은 `supportsUsernameChange`도 반환한다. `pages: null`은 일부 기존 계정 호환용이므로 신규 계정의 무조건 전체 권한과 혼동하지 않는다.

공통 UI가 사용하는 API는 다음과 같다. UI prefix와 API prefix가 다른 서비스는 네이티브 매핑을 사용한다.

| 서비스 | 세션 | 비밀번호 | 사용자 목록·생성/개별 편집 |
|---|---|---|---|
| bali/canggu | `api/auth/ui/session` | `api/auth/ui/password` | `api/auth/users`, `api/auth/users/<username>` |
| gimpo/samsung | `api/auth/ui/session` | `api/auth/ui/password` | `api/auth/users`, `api/auth/users/<username>` |
| tashkent | `/api/auth/ui/session` | `/api/auth/ui/password` | `/api/auth/users`, `/api/auth/users/<username>` |
| seongnam | `api/v1/auth/ui/session` | `api/v1/auth/ui/password` | `api/v1/auth/ui/users`, `api/v1/auth/ui/users/<username>` |
| seoul | `api/ui/session` | `api/ui/password` | `api/ui/users`, `api/ui/users/<username>` |

상대 경로는 해당 서비스 prefix 또는 Seongnam의 `window.API_BASE_URL` 뒤에 연결한다. Bali/Canggu/Seongnam은 기존 Bearer 토큰, 나머지는 네이티브 Cookie를 사용한다. 공통 UI 계약이 성공 상태 코드·기존 응답 형식을 전부 같은 값으로 바꾸지는 않는다.

비밀번호 요청은 `current_password`, `new_password`, `confirm_password`를 보낸다. UI가 불일치를 먼저 막고 서버도 현재 비밀번호·새 비밀번호 확인·길이를 검사한다. `reauthenticate` 응답이면 공통 UI가 네이티브 토큰 정리/재로그인을 안내한다. 기존 API의 계약을 보존하므로 세션 유지·취소의 세부 동작은 서비스별이다.

사용자는 GET 목록, POST 생성, PATCH 개별 편집을 사용한다. 역할·페이지·초기 비밀번호는 서버에서도 검사한다. 계정 생성 화면의 비밀번호 확인은 UI에서 비교하며 네이티브 생성 요청에 확인 필드를 새로 강제하지 않는다. 비밀번호 변경의 서버 확인 계약과 구분한다.

서버는 매 요청 현재 역할·페이지를 확인한다. UI 메뉴 제한은 보조 표현이다. Canggu WebSocket과 Seoul 필터 없는 전체 조회, Gimpo 개요 집계도 별도로 검사한다. 새 페이지를 추가하면 카탈로그뿐 아니라 API 매핑·데이터 조회·메뉴·초기 진입·권한 테스트를 함께 변경한다. Seoul의 `routes` 페이지는 현재 네이티브 auth 모듈에서 공통 목록을 확장하므로 이 등록도 보존한다.

## 6. 최초 관리자 등록

Gimpo/Tashkent는 먼저 Canggu 로그인 API를 호출한 뒤 반환 토큰으로 현재 `/api/auth/me`의 관리자 역할을 확인한다. 로그인 응답에 적힌 역할만 신뢰하지 않는다. 고정된 내부 서비스 주소, 제한된 응답 크기·시간, 리다이렉트 차단으로 검증한다. 확인용 비밀번호·토큰은 저장하지 않는다.

```mermaid
sequenceDiagram
  participant U as 사용자
  participant S as Gimpo 또는 Tashkent
  participant C as Canggu 인증 서버
  U->>S: Canggu 확인 정보 + 새 독립 계정
  S->>C: 로그인 후 현재 관리자 역할 확인
  C-->>S: 현재 역할
  S->>S: 최초 등록 여부 재확인·원자적 저장
  S-->>U: 생성 결과와 새 서비스 로그인 안내
```

동시 등록은 저장소의 최초 등록 검사·트랜잭션으로 한 번만 허용한다. 두 서비스는 다른 계정 저장소이며 Canggu 통합 SSO가 아니다.

## 7. 변경·검증 절차

먼저 작업트리와 `AGENTS.md`를 확인하고 관련 없는 변경을 구분한다. 서비스가 별도 기능을 추가해 복사본이 달라졌다면 공통 원본과 네이티브 변경을 먼저 병합·검토한다. 이 경우 `--apply`로 생성 파일을 덮어써 기능을 잃지 않도록 한다. 소스 수정 후 다음을 실행한다.

```sh
python3 scripts/build.py
python3 scripts/integrate.py --check
# 차이가 승인된 웹 변경인지 검토한 뒤:
python3 scripts/integrate.py --apply
python3 scripts/sync-server.py --apply
npm run check
```

이후 변경된 서비스의 네이티브 웹/서버 빌드와 회귀를 실행한다. 기본 공통 검사가 서비스 전체 테스트를 대신하지 않는다. 형제 디렉터리에 7개 저장소가 있어야 통합 검사가 가능하다. 일부 보존 검사는 로컬 원본 snapshot 또는 `tests/contract-baselines.json`의 이전 Git 이력이 필요하다.

| 검사 | 실행/증거 | 범위 |
|---|---|---|
| 공통 | `npm run check` | 생성물, 연동, 범위, 업무 계약, 구문·토큰 |
| 화면 | `node tests/browser.cjs` | 실제 번들+API mock, Light/Dark × 1440/375px |
| 개별 실제 HTTP | `tests/*-browser.cjs`, fixture 서버 | 임시 계정/DB, 로그인·권한·비밀번호·업무 흐름 |
| 서버 | 각 서비스 네이티브 테스트 | 역할 변경, 허용/거부, 저장·세션·기존 계약 |
| 운영 화면 | `node tests/live-web.cjs` | GET 중심, 실제 주소·로그인·테마·자산 |

브라우저 검사는 Playwright와 Chromium이 필요하다. 공통/운영 검사는 `PLAYWRIGHT_MODULE`로 모듈 경로를 지정할 수 있다. 개별 fixture 검사는 파일의 의존성·전용 테스트 DB 조건을 먼저 확인한다. 테스트용 DSN을 운영 DB로 교체하지 않는다.

기록상 공통30, 로컬28화면, 운영14화면을 통과했다. Seongnam 전체 테스트의 기존 실패2건과 운영 계정 변경 검사를 수행하지 않은 한계는 [배포 기록](platform-release.md)에 명시했다. 이 수치는 당시 실행 결과이며 향후 실행 결과를 미리 보증하지 않는다.

## 8. 릴리스와 배포

도구는 운영 변경을 수행하므로 실제 릴리스 작업에서만 실행한다. 이 설명서 작성 작업은 문서만 저장한다.

준비 조건:

1. 승인된 7개 범위와 현재 source branch를 확인한다.
2. 공통/서비스 소스·네이티브 빌드가 일치하고 검증되었는지 확인한다.
3. 공통 소스를 커밋한다. prepare는 현재 HEAD 앞12자를 이미지 태그로 사용하므로, 같은 태그로 다른 payload를 재게시하지 않는다.
4. Docker/Kubernetes 접근과 현재 운영 이미지의 로컬 RepoDigest를 준비한다. prepare가 이미지를 자동 pull하거나 의존성을 설치하지 않는다.
5. `.local/release/baseline.json`에 대상 인벤토리가 필요하다. 영구 보존한 release.json의 7개 주 서비스 항목을 복구 자료로 사용할 수 있으나 namespace/deployment/container가 현재 구성과 같은지 확인한다.
6. 기존 `.local/platform-release/`를 삭제하지 말고 릴리스별 보관 경로로 보존한다. prepare는 기존 컨텍스트 덮어쓰기를 거부한다.

실행 순서:

```sh
python3 scripts/release-web.py prepare
python3 scripts/release-web.py build
# 최종 이미지 자체의 격리된 런타임 검사 후:
python3 scripts/release-web.py push
python3 scripts/prepare-deploy.py
# 서비스별 승인 파일을 검토·커밋한 뒤:
python3 scripts/deploy-web.py --deploy
# 실제 주소의 GET 기반 확인:
node tests/live-web.cjs
```

prepare는 실제 운영 컨테이너 이미지→불변 digest를 조회하고, 허용된 UI/계정 서버 파일만 현재 이미지 위에 추가한다. 별도의 패키지 업그레이드를 하지 않는다. payload 파일 해시를 기록하고 build/push 전에 변경 여부를 검사한다. Bali는 `/demo-app/` base와 기존 API 경로를 유지한다. 7개 주 이미지 외에 Bali API·Seongnam API가 추가되어 총9개다.

`prepare-deploy.py`는 승인된 이미지 참조만 소스 매니페스트에 기록한다. 소스 커밋은 별도 단계다. `deploy-web.py`는 서비스 브랜치를 push하고 다음 방식으로 반영한다.

| 서비스 | 방식 | GitOps Application |
|---|---|---|
| canggu | GitOps, `canggu-platform` | `canggu` |
| gimpo | GitOps, `main` | `gimpo-velero-dashboard` |
| samsung | GitOps, `main` | `traffic-ops` |
| seongnam | GitOps, `main`, API·dashboard 함께 | `os-monitor-prod` |
| seoul | GitOps, `main` | `k8s-cluster-monitor` |
| bali | 기존 직접 관리, API 먼저 | 해당 없음 |
| tashkent | 기존 직접 관리 | 해당 없음 |

GitOps 대상에 수동 set image를 섞지 않는다. 스킬 근거는 `/ai/seongnam/.claude/skills/argocd-gitops/SKILL.md`이다. 배포 도구는 현재 이미지가 준비 시 oldImage 또는 이번 newImage와 다르면 동시 배포로 판단해 중단한다. Ready는 이미지·관측 generation·updated/ready/total replica가 선언 수와 맞는지 검사한다. 이것이 업무 기능의 의미 검증을 대체하지는 않는다.

## 9. 장애 확인과 복구

| 상황 | 확인/조치 |
|---|---|
| STALE 생성물 | 원본에서 build→승인된 연동→check. dist만 고치지 않음 |
| prepare 컨텍스트 존재 | 기존 결과를 릴리스별 보관 후 새 준비. 덮어쓰기·무조건 삭제 금지 |
| RepoDigest 없음 | 현재 운영 이미지 참조 확인 후 필요한 이미지만 pull/inspect |
| 동시 배포 감지 | 다른 변경 확인, 최신 운영 기준 재준비·재검증. 강제 덮어쓰기 금지 |
| Ready 실패 | 이미지/상태/허용된 이벤트부터 확인. 운영 자격증명·데이터 덤프 금지 |
| 계정 저장 불가 | Gimpo 전용 PVC·UID/GID·쓰기 가능 여부 확인. 계정 파일 초기화 금지 |
| 권한 UI와 API 불일치 | session/catalog와 네이티브 API 매핑 확인. 서버 거부를 UI에서 우회하지 않음 |

GitOps는 검증된 이전 이미지 참조로 소스 매니페스트를 되돌려 커밋/push하고 동기화를 확인한다. 직접 관리 서비스는 소스와 실제 Deployment 이미지 참조를 함께 맞춘다. `release.json`의 oldImage/base는 당시 복구 참고 자료이며 현재 사용 가능한 복구 대상을 별도로 확인한다.

계정 부가 테이블·파일·기존 볼륨을 롤백 명목으로 삭제하지 않는다. Gimpo/Tashkent의 인증 없는 과거 이미지로 돌아가면 접근 보호가 사라질 수 있으므로 접근통제를 유지하는 복구 대상을 선택한다. 복구 후 Ready와 실제 화면·접근 제한을 함께 확인한다.

## 10. 저장·증거·향후 자율 작업

Git에는 공통 소스·생성물·문서·테스트와 비밀이 없는 배포 메타데이터를 저장한다. 서비스별 코드는 각 저장소에 별도로 커밋한다. `.local/`의 원본 백업·로그·이미지 컨텍스트 전체를 add하지 않는다. 운영 비밀번호·환경 파일·DB·계정 파일·토큰은 문서나 백업 artifact에 포함하지 않는다.

[영구 보존 배포 증거](releases/0.4.0/README.md)는 release 파일 해시와 Ready 결과의 시점 기록이다. 새 릴리스는 별도 버전 디렉터리에 기록하며 기존 성공 기록을 덮어쓰지 않는다.

사용자가 요청한 `/loop` 방식의 후속 작업은 다음 반복 절차로 수행한다. 이 문서가 `/loop` 명령을 설치하거나 백그라운드 실행기를 생성하는 것은 아니다.

1. README·AGENTS·실제 작업트리·필요한 현재 운영 상태를 확인한다.
2. 승인 범위를 유지하고 다음 미완료 항목을 하나씩 구체적으로 처리한다.
3. 변경에 맞는 생성·네이티브 빌드·회귀·화면 검사를 수행한다.
4. 실패를 원인별로 해결하고 관련 없는 변경을 보존한다.
5. 승인된 배포 작업이면 소스 커밋·이미지·매니페스트·운영 확인을 맞춘다.
6. 결과·검증 한계·변경 파일을 기록하고 로컬 커밋·원격 저장을 확인한다.
7. 요청한 결과가 실제로 충족되면 완료를 알리고, 결정이 필요한 경우에만 구체적인 자료와 함께 사용자에게 확인한다.

같은 설명을 반복하거나 계획만 재작성하는 것을 진행으로 세지 않는다. 문서만 바뀐 작업은 서비스 이미지 재배포를 하지 않는다. 새 서비스 추가·파괴적 마이그레이션·관련 없는 기능 변경은 이번 7개 서비스 승인 범위에서 추정해 실행하지 않는다.


## 11. 2026-11-23 문서 정리 시점 확인

문서 작성 후 링크와 영구 보존 JSON의 원본 일치를 검사했고 공통 build 일치도 통과했다. 별도 작업 후 gimpo HEAD는 `8cbefa6`이며, 현재 통합 검사에는 `frontend/src/views/EtcdView.vue`가, 서버 동기화 검사에는 `backend/src/access/web_access.ts`가 차이로 나타났다. `npm run check`는 통합 검사에서 중단되었으므로 이번 문서 변경에 대해 전체 계약 검사가 새로 통과했다고 주장하지 않는다.

이 차이는 문서 요청 전에 서비스 저장소에 반영된 별도 작업이며 해당 작업트리는 깨끗했다. 문서 작업에서는 서비스 파일을 변경하거나 과거 공통 어댑터를 다시 덮어쓰지 않았다. 새 기능을 반영할 후속 작업에서는 페이지 카탈로그·정책·생성/연동 규칙·보존 검사를 함께 검토한다. 본 설명서의 운영 이미지와 회귀 수치는 명시한 0.4.0 배포 시점의 기록이다.
