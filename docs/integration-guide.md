# 통합과 업데이트

각 저장소는 독립 빌드 가능하도록 생성 CSS 사본을 포함한다. `/ai/web-standard` 절대 경로 import나 외부 CDN은 없다.

1. src/ 또는 integrations/에서 수정.
2. `python3 scripts/build.py`로 공통 및 프로젝트 번들 생성.
3. `python3 scripts/integrate.py --check`로 불일치 확인.
4. 승인된 적용 범위에서 `--apply`로 생성 CSS와 제한된 UI 연결부 갱신.
5. `npm run check`와 프로젝트 빌드·회귀 검사.

루트 html에 `ws-app ws-project-{name}`을 지정한다. 라이브러리 → 기존 CSS → 생성 CSS 순서다.
프로젝트 CSS 사본은 기능 로직과 분리하며 직접 편집하지 않는다.
Light/Dark를 하위 wrapper에만 두지 않는다. Element Plus의 body popup에도 루트 토큰이 적용된다.
선택적 `dist/theme.js`는 명시적 data-ws-theme-select 컨트롤과 별도 키 web-standard:theme만 사용한다. 현재 앱은 JS 추가 없이 시스템 테마를 따른다.

samsung은 기존 inline 스타일 뒤에 생성 CSS 블록을 삽입한다. 새 정적 라우트나 파일 읽기·API 처리를 추가하지 않아 기존 컨테이너 복사 방식과 서브패스 동작을 유지한다.
pangyo는 CSS import가 Vite 산출물에 포함되어 기존 서비스워커의 해시/캐시 대상이 된다.

원본 백업은 `.local/originals/`에 있다. 롤백 시 현재 변경과 원본을 비교해 UI 연결부만 복원하고 추가된 CSS를 제거한다. 다른 작업을 덮어쓰는 git reset은 사용하지 않는다.
`docs/integration-manifest.json`은 갱신 파일과 해시를 기록한다.

기존 `/ai/web-*.csv/txt`는 보존하고 docs/research/에 당시 조사본을 보관했다. 현재 대상의 원본 목록은 docs/inventory.json이다.
