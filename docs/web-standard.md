# 웹 표준과 변경 경계

- 의미에 맞는 HTML과 기본 button/input/select/dialog를 우선한다.
- 입력에 label 또는 접근 가능한 이름을 제공하고 focus-visible을 유지한다.
- disabled/readonly/invalid/hidden의 기존 의미를 보존한다.
- 상태는 색과 텍스트를 함께 사용한다. 모든 테마에서 일반 본문 대비 4.5:1을 목표로 검증한다.
- Grid/Flex, CSS custom properties, 미디어 쿼리 기반 반응형을 사용한다.
- reduced-motion을 존중하며 기본 폰트는 네트워크에 의존하지 않는다.
- Element Plus 파생색에는 color-mix 지원이 필요하다. 현재 Chromium 검증 결과와 다른 브라우저 미검증을 구분한다.
- PWA 자산은 앱 빌드에 포함한다. 업무 데이터 저장소·API·인증·서비스워커 알고리즘은 변경하지 않는다.
- 웹/Tauri 공용 UI는 바뀔 수 있으나 Rust·네이티브 명령·서버 계약은 변경하지 않는다.
