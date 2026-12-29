# 공통 인증 UI v0.3.0

v0.3은 로그인 카드·계정 메뉴·비밀번호 변경 창의 구조와 치수를 공유한다.

- 로그인 카드: 잠금 아이콘, 로그인 제목, 서비스 설명, 아이디/이메일, 비밀번호, 전체 폭 로그인 버튼. 데스크톱 420px, 375px 화면 335px, 입력 44px, 반경 16px.
- 계정 메뉴: 기존 비밀번호 변경·로그아웃을 공통 메뉴에서 호출. pangyo는 기존 계정 진입과 복합 계정 dialog를 보존하며 로그인 카드만 공유한다.
- 비밀번호 변경: 현재/새/확인 입력, 취소와 변경 사항 저장. canggu 확인 입력은 UI에서만 검증하며 기존 API 본문을 보존한다.
- 삼성의 아이디 변경은 선택적 펼침 안에 보존한다. 길이와 변경 후 세션 정책은 각 기존 서버 기준이다.
- controller는 인증 요청·토큰·쿠키를 다루지 않는다. 기존 폼과 이벤트를 호출하며 React 소유 노드를 이동하지 않는다.

| 서비스 | 로그인 | 비밀번호 변경 |
|---|---|---|
| bali | 공통 카드 | 기존 API 없음 |
| canggu | 공통 카드 | 공통 창 + 확인 입력 |
| pangyo | 계정 dialog 안 공통 카드 | 기존 API 없음 |
| samsung | 공통 카드 | 공통 native dialog |
| seongnam | 공통 카드 | 공통 native dialog |
| seoul | 공통 카드 | 공통 native dialog |
| gimpo / tashkent | 기존 인증 화면 없음 | 기존 인증 화면 없음 |

검증: 6개 로그인 카드의 실제 치수 × 3개 화면/테마, mock 로그인/저장/로그아웃, 계정 메뉴, 비밀번호 불일치/취소/Escape, 실제 삼성 템플릿. pangyo make check(113 단위·34 E2E와 Rust), 삼성 pytest 264개 통과. 운영 비밀번호는 검사에서 변경하지 않는다.

원본: src/components/auth.css, src/behaviors/auth.js. 각 앱 마크업이 달라지면 controller의 연결 선택자와 브라우저 회귀를 함께 갱신한다.


## 2026-12-22 · 신규 로컬 계정의 최초 로그인

공통 SQLAlchemy/FastAPI 및 파일/Fastify 어댑터와 web_login.html에 적용한다. 기존 서비스별 인증 코드는 별도 연동 대상이다. Canggu 확인 및 최초 등록 절차를 유지하며 기본 인증정보를 자동으로 주입하지 않는다.

- 최초 관리자 등록과 관리자의 신규 계정 생성 시 서버가 변경 의무를 함께 저장한다. 클라이언트가 해제할 수 없다. 기존 SQL 사용자에게는 별도 ws_ui_password_pending 행이 없으며 기존 JSON 사용자는 mustChangePassword 필드가 없어도 정상 계정이다. 사용자명이나 비밀번호로 기존 계정을 추정하지 않는다.
- 로그인 응답에서 mustChangePassword가 true이면 next는 서비스 기준 /login이다. 상태 조회를 통해 새로고침 시에도 변경 양식만 표시한다. 현재 비밀번호를 확인하고 새 비밀번호 8자 이상 및 재입력 일치를 검사한다. 동일한 비밀번호는 거부한다.
- 제한 세션에는 GET /api/auth/ui/session의 최소 정보, POST /api/auth/ui/password 및 POST /api/auth/logout만 허용한다. 공개 로그인·상태·등록·정적 자원·헬스 경로는 기존 공개 정책을 유지한다. 등록은 최초 1회만 가능하다. 보호 화면은 로그인으로 이동하며 업무 API는 403 PASSWORD_CHANGE_REQUIRED로 거부한다. 관리자 권한보다 이 검사를 먼저 수행한다.
- 성공 시 같은 저장 작업에서 해시를 교체하고 변경 의무 및 모든 기존 세션을 제거한다. 새 비밀번호로 다시 로그인해야 한다. 실패하거나 로그아웃하면 변경 의무가 남는다.
- 소비 서비스는 로그인 템플릿과 서버 어댑터를 함께 갱신해야 한다. 독자 인증·WebSocket 등 별도 경로에는 동일한 서버 검사를 연동하고 우회 여부를 검증한다. 변경 의무가 남아 있는 상태에서 구버전 어댑터로 되돌리면 차단이 해제될 수 있다.

검증 명령은 python3 scripts/build.py --check, python3 -m pytest tests/server_sql_auth.py, node --test tests/gimpo-auth.cjs 이다. Node 테스트는 인접 Gimpo의 개발 의존성만 참조하여 공통 산출물을 임시 경로에서 컴파일한다. tests/first_login_browser.py는 Playwright Python v1.48.0 이미지의 Chromium에서 /dist 읽기 전용 마운트와 모의 API를 사용한다.
