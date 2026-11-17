# 검증 결과 — 2026-11-17

## 수행한 검증

- `npm run check`: 빌드 재현성, 8개 앱 통합 일치, 12개 계약 검사 통과.
- bali: 잠금 파일 기준 `npm ci --no-audit --no-fund`, `npm run build` 통과. 기존 react-scripts 유지.
- canggu: TypeScript + Vite `npm run build` 통과.
- gimpo: vue-tsc + Vite `npm run build` 통과.
- pangyo: `make check` 통과. 웹 단위 113개, 브라우저 E2E 34개, Rust fmt/clippy/test, JSON·기존 guard 포함. E2E는 기존 로컬 테스트 Postgres를 사용한 서버 계정/동기화까지 포함했다. 운영 DB나 배포에는 접근하지 않았다.
- samsung: 기존 전체 Python 테스트 264개 통과. non-UI Python AST 일치 검사로 라우트·인증·데이터·SVG 생성 코드 보존 확인.
- Chromium 화면 24개: 8개 앱 × 데스크톱 Light(1440px), 데스크톱 Dark(1440px), 모바일 Dark(375px). 공통 토큰·배경·폰트 확인, 가로 넘침 없음, pageerror 없음.
- 카탈로그: OS Dark보다 명시적 Light 우선, 선택 저장·새로고침 유지, 키보드 포커스, dialog Escape·포커스 복귀.
- bali 실제 React UI + mock API: 로그인 → 메모 저장 → 로그아웃.
- canggu 실제 React UI + mock API: 로그인 → 읽기 전용 표시 → 비밀번호 변경 창 열기/취소 → 로그아웃.
- gimpo 실제 Vue UI + mock API: 모바일 Dark 스케줄 생성 창의 너비·표면·body popup 토큰·취소 확인. 실제 스케줄은 생성하지 않았다.
- pangyo 실제 웹 UI: 모바일 Dark에서 IndexedDB 저장 → 새로고침 보존 → Markdown 다운로드 확인. 기존 E2E에서 오프라인·내보내기·Undo/Redo·동기화·충돌 보존 회귀 통과.
- semantic 텍스트 조합 16개(두 테마 × 8쌍) 대비 4.5:1 이상.
- 앱별 Git tracked diff가 허용된 UI 파일·관련 changelog에 한정되는지 검사.

## 증거와 재실행

- `.local/validation/`: 빌드/회귀 로그, `browser.json`, `screenshots/` 24개.
- `docs/integration-manifest.json`: 적용된 앱 파일 SHA-256.
- `docs/changed-files.md`: 변경 파일 목록.
- `python3 scripts/browser-fixtures.py` 후 `node tests/browser.cjs`. Playwright는 기본적으로 이 워크스페이스의 pangyo 설치본을 사용하며, `PLAYWRIGHT_MODULE`로 다른 경로 지정 가능. fixture 생성에는 Jinja2가 필요하다.
- `npm run check`는 추가 npm 의존성 없이 Python 표준 라이브러리만 사용한다. 앱이 없는 독립 체크아웃에서는 통합 검사를 별도로 조정해야 한다.

## 제한 사항

- 화면 검사는 대표 진입 화면이며 모든 데이터/모든 화면 조합의 보장은 아니다.
- seoul/seongnam은 정적 앱과 인증 대기 화면을 mock API로 검사했다. 운영 모니터링 서비스 통합 검증은 하지 않았다.
- samsung은 실제 Python HTML 셸을 AST에서 추출한 fixture로 표시했고, 라우트·인증·조회 동작은 기존 pytest로 검증했다.
- tashkent는 실제 base/new_product Jinja 템플릿을 렌더해 검사했다. 실제 3D 작업 제출·GPU/Blender·저장소 연결은 실행하지 않았다.
- Chromium 이외 브라우저, iOS/Android 실기기, Tauri 패키지 실행은 미검증이다. pangyo의 공유 HTML/CSS는 Tauri의 웹 UI 표시에도 영향을 줄 수 있으나 Rust·네이티브 명령은 변경하지 않았다.
- 기존 프레임워크·정보 배치·일부 기능별 치수와 상태별 SVG는 유지했다. 모든 앱을 동일한 DOM으로 재작성하지 않았다.
- 기본 앱은 시스템 테마를 따른다. 선택적 테마 전환 코드는 카탈로그에서 검증했으며 앱에 새 설정 UI는 추가하지 않았다.
- 기존 도구 경고: gimpo 번들 크기, bali 기존 의존성 deprecated, samsung 기존 Starlette 경고. 이 작업에서 프레임워크 의존성 버전은 변경하지 않았다.
- 위 내용은 초기 소스 검증 시점의 기록이다. 이후 사용자의 명시적 전체 배포 승인에 따라 운영 반영과 실제 URL 검증을 완료했다. 최신 상태는 deployment.md와 production-release.json을 확인한다.
