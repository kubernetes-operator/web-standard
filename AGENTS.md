# web-standard — 에이전트 규칙

공통 규칙은 `/ai/AGENTS.md`(= `/ai/CLAUDE.md`)를 따른다. 이 파일에는 이 프로젝트에만 해당하는 내용만 적는다.

- 소유/프로필: company / library
- 목적: /ai 웹 애플리케이션용 프레임워크 독립 UI·계정·페이지 권한 표준 하나를 유지한다. 배포는 각 소비 앱이 한다.

## 소비 프로젝트
- 대상: bali, canggu, gimpo, samsung, seongnam, seoul, tashkent (7개).
- **제외: /ai/pangyo.** 수정·빌드·발행·push·배포하지 않는다. 이전에 남아 있던 변경은 보존한다(`scripts/scope.py`의 `EXCLUDED`).
  - `integrations/projects/pangyo.css`와 docs의 pangyo 기록은 이력(초기 8개 앱 범위, 현재는 7개 앱으로 대체)이다.
- 웹 UI가 없는 구성요소는 건너뛴다.

## 불변조건
1. 소비 앱의 기능, API 계약, 저장소, 인증, 인프라를 보존한다.
2. 공통 원본은 `src/`, 라이브러리 매핑은 `integrations/element-plus/`, 프로젝트별 bridge는 `integrations/projects/<app>.css`에 둔다.
3. system / Light / Dark 테마를 지원한다. 편집기처럼 치수에 민감한 화면과 모바일 동작은 각 앱에 남긴다.
4. 생성물은 `python3 scripts/build.py`로만 만든다. `dist/`, `css/`, `adapters/`와 소비 앱에 복사된 vendored 파일은 직접 편집하지 않는다.
5. 서버 권한 어댑터는 `scripts/sync-server.py`가 관리하는 생성 파일이다. 원본(`dist/server/`)을 고친 뒤 동기화한다.

## 작업 범위와 금지
- 다른 저장소(소비 앱)는 웹 범위(메뉴·로그인·로그아웃·계정·페이지 권한·비밀번호 변경·테마) 안에서만 바꾼다. 기존 계약을 보존하고, 영속 데이터에 추가 변경이 있으면 마이그레이션을 함께 둔다. 계정 생성·페이지 권한·비밀번호 확인은 서버에서 강제한다.
  - 소비 저장소에 쓰는 작업(`scripts/integrate.py --apply`, `scripts/sync-server.py --apply`, 소비 앱 커밋)은 대상 앱과 변경 내용을 요약해 건별로 사용자 승인을 받는다.
  - 이력: 2026-11 플랫폼 통일 목표에서 7개 앱 대상 계정 생성·페이지 권한·비밀번호 확인 작업을 일괄 허용했던 문구는 삭제했다(현재는 건별 승인).
- `scripts/integrate.py`: `--check`로 점검하고, `--apply`는 승인된 웹 범위에만 쓴다.
- 자격 증명, env 파일, 운영 데이터는 읽거나 수정하지 않는다. 운영 런타임 설정과 데이터 볼륨을 보존한다.
- **운영 배포, 웹 이미지 발행, GitOps 저장소 커밋·push는 건별 사용자 승인 후에만 한다**(`scripts/deploy-web.py`, `release-web.py`, `prepare-deploy.py` 포함). 관련 없는 변경은 보존한다.
  - 이력: 과거 AGENTS 규칙 7·9의 상시 배포 허용 문구는 삭제했다(건별 승인 원칙).
- 검증 범위: 범위(scope), 빌드, 컴포넌트 동작, 테마, 모바일, 소비 앱 기존 기능 회귀.
- 검증 한계와 변경 파일을 기록한다(`docs/platform-release.md`, `docs/changed-files.md`).

## 구조와 명령
- 검증: `npm run check` (build --check → integrate --check → sync-server 확인 → unittest)
- 최초 로그인 격리 점검: `bash tests/first_login_services/run.sh`, 브라우저 회귀: `tests/first_login_services/browser_e2e.cjs`
- 인증 계약: [docs/auth-standard.md](docs/auth-standard.md), 적용 안내: [docs/integration-guide.md](docs/integration-guide.md)
- 배포: 없음(library). 릴리스는 태그 `vX.Y.Z`(승인 후), 실제 배포는 각 소비 앱.
