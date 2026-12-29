# Web Standard v0.4.0

`/ai`의 7개 웹 서비스를 같은 디자인과 계정 설정 경험으로 통일하는 프레임워크 독립 공통 플랫폼이다. 기존 React·Vue·서버 템플릿과 업무 기능을 유지한다. **`/ai/pangyo`는 제외한다. 웹 UI가 없는 구성요소도 대상이 아니다.**

## 현재 상태

2026-11-22 기준 구현·운영 배포·서비스 확인 완료. 2026-11-23 문서와 배포 증거를 정리했다. 이 날짜는 기록 기준이며 이후 운영 상태의 실시간 보증은 아니다.

| 항목 | 적용 결과 |
|---|---|
| 브랜드·로그인 | 공통 심볼 + 서비스명, 동일 로그인 카드·입력·오류 표현 |
| 메뉴·레이아웃 | 상단 64px, 왼쪽 248px, 모바일 drawer |
| 테마 | system / Light / Dark, 브라우저 선택 저장 |
| 비밀번호 | 현재 비밀번호 확인 + 새 비밀번호 두 번 일치, 서버 검사 |
| 계정·권한 | 공통 생성·편집 UI, 서비스별 서버 페이지 권한 검사 |
| 최초 관리자 | gimpo/tashkent에서 Canggu 관리자 확인 후 독립 계정 등록 |
| 기존 기능 | 기존 계정·업무 API·데이터·런타임 설정 보존 |
| 운영 배포 | 웹 7개 + 별도 API 2개, 이미지 태그 `7371e8243124` |

## 설명서와 기록

- [상세 사용 설명서](docs/user-manual.md): 로그인, 최초 관리자, 비밀번호, 계정·페이지 권한, 테마, 문제 해결
- [기술·유지보수 설명서](docs/technical-manual.md): 구조, 어댑터, 저장소, API, 빌드, 검증, 배포·복구, 자율 작업 절차
- [최종 운영 배포 기록](docs/platform-release.md): 서비스 커밋, 변경 파일, 검증 범위·한계
- [진행 내역](docs/platform-plan.md): 요구사항과 날짜별 구현·검증 과정
- [영구 보존 배포 증거](docs/releases/0.4.0/README.md): 이미지 digest·파일 SHA256·배포 준비 상태
- [디자인 기준](docs/design-standard.md), [웹 표준](docs/web-standard.md), [연동 가이드](docs/integration-guide.md)

## 서비스 접속

| 서비스 | 주소 | 최초 이용 |
|---|---|---|
| bali | https://test2.studiobasa.com/demo-app/ | 기존 계정 |
| canggu | https://test2.studiobasa.com/operating/ | 기존 계정 |
| gimpo | https://test2.studiobasa.com/velero/ | Canggu 관리자 확인 후 독립 관리자 등록 |
| samsung | https://test2.studiobasa.com/traffic-dashboard/ | 기존 계정 |
| seongnam | https://test2.studiobasa.com/osmonitoring/ | 기존 계정 |
| seoul | https://test2.studiobasa.com/k8stest/ | 기존 계정 |
| tashkent | http://192.168.77.101:30083/ | Canggu 관리자 확인 후 독립 관리자 등록, 내부망 주소 |

## 진행 내역 요약

| 단계 | 수행 내용 |
|---|---|
| 범위 확정 | 7개 서비스 승인, pangyo 명시적 제외, 웹 UI 없는 구성요소 제외 |
| 디자인 통일 | 공통 토큰·테마·로그인·CI·고정 메뉴·모바일·설정 창 구현 |
| 서버 연결 | 기존 인증 보존, 계정·권한 확장, 비밀번호 확인, 최초 관리자 검증 |
| 회귀 검증 | 공통 계약 30개, 로컬 화면 28조합, 개별 서비스 서버·실제 HTTP 검사 |
| 배포 준비 | 최신 운영 digest 기반 이미지, Canggu 0.1.33·Seoul 0.4.1의 별도 기능 보존 |
| 운영 반영 | GitOps 5개 및 직접 관리 2개 서비스 배포, 총 9개 이미지 Ready 확인 |
| 서비스 확인 | 실제 화면 14조합, 계정 API 무효 세션 거부, 최초 관리자 검증 서버 연결 |
| 저장·인계 | 서비스별 커밋·원격 반영, 사용/기술 설명서와 배포 증거 보존 |

## 개발·검사 시작

Python 3와 Node/npm이 필요하다. 기본 생성·계약 검사는 추가 npm 패키지 설치 없이 실행할 수 있다. 서비스별 빌드와 브라우저 검사에는 각 서비스 의존성과 Playwright가 별도로 필요하다.

```sh
npm run check
npm run preview
# http://127.0.0.1:8099/examples/catalog.html
```

공통 소스를 수정한 경우에만 다음 순서로 생성·연결한다. `--apply`는 다른 서비스 저장소의 승인된 파일도 변경한다.

```sh
python3 scripts/build.py
python3 scripts/integrate.py --check
python3 scripts/integrate.py --apply
python3 scripts/sync-server.py --apply
npm run check
```

## 문서 정리 시점의 검사 상태

2026-11-23 문서 링크와 배포 증거 원본 일치 검사는 통과했고 `build.py --check`도 통과했다. 다만 배포 이후 별도 작업이 반영된 gimpo(`8cbefa6`)에서 `EtcdView.vue` UI 연동 차이와 `backend/src/access/web_access.ts` 서버 어댑터 차이를 확인했다. `npm run check`는 UI 연동 단계에서 중단되어 이번 문서 작업에서 30개 계약 검사를 재완료하지 않았다. 아래의 30개/28개/14개 통과 수치는 0.4.0 배포 당시 기록이다.

이번 요청에서는 해당 서비스 파일을 수정·동기화·배포하지 않았다. 후속 연동 작업은 새 네이티브 기능과 공통 원본의 차이를 먼저 검토해야 한다.

## 저장소 구조

| 경로 | 역할 |
|---|---|
| `src/` | 공통 CSS·테마·로그인·shell·설정·계정 정책의 원본 |
| `integrations/projects/` | 서비스별 스타일 연결 |
| `integrations/element-plus/` | Element Plus 토큰 연결 |
| `dist/` | 생성한 CSS/JS/서버 어댑터와 SHA256 manifest |
| `scripts/` | 생성, 범위 검사, 연동, 릴리스·배포 도구 |
| `tests/` | 생성물·업무 계약·권한·화면 회귀 |
| `docs/` | 설명서, 진행 내역, 배포 증거 |
| `examples/` | 공통 컴포넌트 카탈로그 |
| `css/`, `adapters/` | 기존 공개 경로 호환용 생성 파일 |
| `.local/` | Git 제외 로컬 원본 백업·테스트 로그·이미지 컨텍스트 |

## 검증 범위와 보존 원칙

공통 검사 30개, 로컬 28개 화면 조합과 운영 14개 화면 조합을 통과했다. 상세 서버 검사 수와 실제 HTTP 검증은 [배포 기록](docs/platform-release.md)에 있다. 운영 계정으로 업무 데이터를 변경하는 검사는 수행하지 않았다. Seongnam 전체 단위 검사에는 원본에서도 재현된 기존 실패 2건이 남아 있으며, 이번 계정·권한 PostgreSQL 검사 10개는 통과했다.

`dist/`와 서비스에 복사된 생성 파일을 수동 편집하지 않는다. 운영 자격증명·환경 파일·생산 데이터는 문서/저장 대상에 포함하지 않는다. 기존 설정·볼륨·관련 없는 변경을 보존한다. `.local/` 전체를 Git에 추가하지 않으며, 공유 가능한 배포 메타데이터만 `docs/releases/0.4.0/`에 보존했다.

`docs/deployment.md`, `docs/validation.md`, `docs/production-release.json` 등 초기 배포 문서는 과거 기록이다. 현재 범위와 최종 상태는 이 README 및 `docs/platform-release.md`를 우선 확인한다.


<!-- ai-standard:2026-12-22 -->
## 최초 로그인과 개발 기준

Python·Node 인증 어댑터와 공통 변경 양식의 계약은 [인증 표준](docs/auth-standard.md)에 정의한다. 원본 수정 후 `python3 scripts/build.py --check`로 생성물을 확인한다. 배포 단위는 이 라이브러리를 사용하는 각 서비스다.

비밀번호 변경 전에는 일반 화면을 열 수 없고 보호된 업무 API는 HTTP 403을 반환한다. 새로고침하거나 로그아웃해도 변경 의무는 유지된다. 변경이 끝나면 새 비밀번호로 다시 로그인한다. 기존 사용자의 비밀번호는 유지한다.

격리 환경에서 `bash /ai/web-standard/tests/first_login_services/run.sh`로 접근 제한을 점검한다. 브라우저 회귀 검사에는 같은 디렉터리의 `browser_e2e.cjs`를 사용한다.

### 개발 기준

개발 경로는 `/ai/web-standard`이다. 과거 문서의 초기화·배포 절차와 차이가 있으면 아래 내용을 신규 개발 목표로 삼되 기존 운영 설정은 유지한다. 상세 기준은 /ai/DEVELOPMENT-STANDARD.md, 조사 근거는 /ai/PROJECT-GAP-ANALYSIS.md를 참조한다.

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
