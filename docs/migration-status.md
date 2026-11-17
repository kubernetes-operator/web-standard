# 적용 현황

8개 프로젝트에 v0.2.0 공통 CSS와 루트 범위를 연결했다. 기본 테마는 모두 OS 설정을 따른다.

| 앱 | 적용 방식 | 보존한 기능/구조 |
|---|---|---|
| bali | CSS import + 표시용 인라인 토큰 | 로그인·메모 요청/이벤트/글자 제한 |
| canggu | CSS import + 상태 배경 매핑 | 운영 제어·인증·리소스 편집·실시간 처리 |
| gimpo | CSS import + Element Plus 파생색 + 표시용 색상 토큰 | Vue 컴포넌트·백업/복구 요청·대화상자 |
| pangyo | CSS import | 편집기 치수·모바일 키보드·PWA·로컬 저장·내보내기 |
| samsung | 생성 inline CSS + html 범위 | Python 라우트·인증·데이터·SVG 의미/애니메이션 |
| seongnam | 정적 CSS link | API·로그인·탭·수집/분석 처리 |
| seoul | 정적 CSS link | 점검·탭·자동 새로고침·API |
| tashkent | 공통 base template CSS link + viewport | 폼 action/name·제품·프리셋·생성 작업 |

정보 구조와 일부 기존 치수·상태 SVG는 각 앱이 관리한다. 모든 화면을 같은 레이아웃으로 강제 교체하지 않았다.
검증된 범위와 미검증 범위는 validation.md를 확인한다. 후속 사용자 승인에 따른 운영 배포는 deployment.md에 기록했다. 실기기 검증은 포함하지 않는다.
