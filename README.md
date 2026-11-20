# Web Standard v0.4.0

`/ai/pangyo`를 제외한 `/ai` 웹 UI 7개의 공통 디자인·웹 표준. React/Vue/서버 템플릿은 유지하고 화면 표현만 통일한다.

- `src/`: 토큰, 시스템/Light/Dark 테마, 기본 스타일, 컴포넌트, 선택적 레이아웃과 테마 동작
- `integrations/`: 프로젝트별 기존 변수 연결 및 Element Plus 매핑
- `dist/`: 빌드 산출물과 SHA-256 manifest
- `examples/`: 컴포넌트 카탈로그와 화면 패턴
- `scripts/`: 표준 라이브러리 Python 빌드·8개 앱 연결
- `tests/`: 배포 일치·업무 로직 보존·범위 검사
- `docs/`: 디자인, 웹 표준, 적용 규칙과 검증 결과
- `css/`, `adapters/`: v0.1 공개 경로 호환용 생성 파일

```sh
npm run build
npm run integrate       # 승인된 웹 파일만 변경; 원본 .local/originals에 보관
npm run check
npm run preview         # http://127.0.0.1:8099/examples/catalog.html
```

추가 npm 패키지 없이 빌드·범위 검사가 가능하다. 브라우저 검사는 Playwright가 있는 환경에서 `PLAYWRIGHT_MODULE=/path/to/playwright node tests/browser.cjs`로 실행한다.

API·인증·저장 로직은 유지한다. 초기 구현 후 사용자 승인에 따라 8개 운영 웹 서비스에 배포했다. 실제 접속 주소와 배포·롤백 기록은 `docs/deployment.md`, 소스 검증은 `docs/validation.md`를 확인한다.

배포 도구 `scripts/release-web.py`, `scripts/deploy-web.py`는 승인된 운영 릴리스 전용이며 기본 빌드·검사에서 실행되지 않는다. 운영 이미지 snapshot(.local/release/baseline.json)이 필요하고, prepare/build/push/deploy를 각각 명시해야 한다.

현재 플랫폼 통일 목표와 미완료 기능은 docs/platform-plan.md를 기준으로 추적한다. CI는 공통 심볼과 서비스명 조합이다.
