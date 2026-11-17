# 운영 배포 완료 — Web Standard 0.2.0

2026-11-17 사용자의 전체 운영 배포 승인에 따라 8개 웹 서비스에 반영했다.

| 프로젝트 | 접속 주소 | 준비 상태 |
|---|---|---|
| bali | https://test2.studiobasa.com/demo-app/ | 1/1 |
| canggu | https://test2.studiobasa.com/operating/ | 1/1 |
| gimpo | https://test2.studiobasa.com/velero/ | 1/1 |
| pangyo | https://note.studiobasa.com/ | 1/1 |
| samsung | https://test2.studiobasa.com/traffic-dashboard/ | 1/1 |
| seongnam | https://test2.studiobasa.com/osmonitoring/ | 2/2 |
| seoul | https://test2.studiobasa.com/k8stest/ | 1/1 |
| tashkent | http://192.168.77.101:30083/ | 1/1 |

tashkent는 기존 내부망 NodePort 주소다. 외부 공개 경로나 인증 정책은 추가하지 않았다. 테마는 OS 설정을 따른다. 기존 탭은 새로고침하고, PWA는 기존 새 버전 안내를 통해 갱신할 수 있다.

## 적용과 검증

- GitOps: canggu/gimpo/seongnam/samsung/seoul의 웹 소스·이미지 태그 커밋을 push하고 ArgoCD 동기화를 확인했다.
- bali/tashkent는 기존 직접관리 Deployment의 웹 컨테이너 이미지만 교체했다.
- pangyo는 기존 Helm 값과 차트를 재사용하고 이미지 repository/tag만 갱신했다(Helm revision 25). 네이티브 설치 파일은 교체하지 않았다.
- 모든 새 이미지는 실행 중이던 기존 image digest 위에 웹 자산만 덧붙였다. 기존 파일시스템 레이어·실행 명령·환경 기본값·사용자·포트 설정 동일성을 검사했다.
- 8개 실제 원래 접속 URL에서 새 HTML 표식 확인. 8개 서비스 × 데스크톱 Light/모바일 Dark = 16개 운영 화면에서 HTTP 200, 시스템 폰트, 테마 배경, 자체 CSS/JavaScript 로딩, pageerror 없음 확인.
- 운영 검사는 GET 중심이며 로그인·계정 변경·업무 생성/삭제를 실행하지 않았다. 외부 통계 스크립트 차단은 서비스 자체 자산과 구분했다.
- 별도 API/agent/collector/operator 5개 이미지가 배포 전과 동일한 것을 확인했다. PVC·Secret·업무 설정을 변경하지 않았다.

## 운영 경로에 맞춘 보완

- bali는 운영 JS의 UI 문자열만 치환하여 /demo-app API base와 401 이동 경로를 보존했다(AST 비교 통과). 기존 Gateway가 처리하는 /static/css/ 아래에 해시가 붙은 공통 CSS를 배치했다. 로컬 원본과 운영 전용 API 경로의 차이가 있어 전체 로컬 번들을 운영에 덮어쓰지 않았다.
- pangyo는 운영 중이던 JavaScript를 보존하고 HTML/CSS 및 서비스워커 상수만 갱신했다. ASSETS에 쿼리를 포함한 CSS 요청 주소를 정확히 넣어 오프라인 Dark·저장·새로고침·Markdown 다운로드를 검증했다.

## 기록과 롤백

- docs/production-release.json: 실제 이미지·URL·이전 digest.
- .local/release/: 이전 웹 자산, Dockerfile, payload, 이미지 빌드/게시 로그, 배포 결과.
- .local/validation/live/: 실제 화면 16개와 구조화된 결과.
- GitOps 롤백: 해당 배포 매니페스트의 웹 이미지 태그만 이전 값으로 되돌려 commit/push하고 Synced/Healthy를 확인한다.
- bali/tashkent 롤백: 해당 Deployment의 웹 컨테이너 이미지만 production-release.json의 이전 base digest로 지정한다.
- pangyo 롤백: helm rollback memonest-api 24 -n memonest --wait. DB/PVC를 제거하거나 재초기화하지 않는다.

모든 사용자 업무 흐름과 실기기를 전수 검증한 것은 아니다. 앞선 로컬 회귀와 이번 실제 접속 검증 범위를 구분한다.
