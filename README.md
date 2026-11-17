# Web Standard v0.2.0

`/ai` 웹 UI 8개의 공통 디자인·웹 표준. React/Vue/서버 템플릿은 유지하고 화면 표현만 통일한다.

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

배포·커밋·API·인증·저장 로직을 변경하지 않는다. 자세한 범위는 `docs/integration-guide.md`, 실제 검증은 `docs/validation.md`를 확인한다.
