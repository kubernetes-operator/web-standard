# 0.4.0 배포 증거 보존본

2026-11-22 운영 배포 후 기록을 2026-11-23 Git 관리 경로에 보존했다. 원본은 `.local/platform-release/`이다. 운영 자격증명·환경 파일·계정 DB·업무 데이터·이미지 컨텍스트는 포함하지 않는다.

| 파일 | 내용 |
|---|---|
| [release.json](release.json) | 7개 웹+2개 API의 oldImage/base digest/newImage, 소스 revision, payload 파일 SHA256 |
| [deployment-results.json](deployment-results.json) | 9개 배포의 순차 Ready 결과 |
| [final-readiness.json](final-readiness.json) | 최종 이미지·generation·replica 준비 상태 재확인 |

이미지 태그는 공통 소스 커밋 `7371e8243124`이다. 각 서비스 소스 커밋과 변경 파일은 [운영 배포 기록](../../platform-release.md)에 있다. 웹 서비스의 접속 주소도 그 기록을 따른다.

이 자료는 당시 상태의 증거이며 현재 클러스터 상태를 실시간 조회하지 않는다. 새 릴리스에 그대로 복사해 성공 증거로 사용하지 않는다. 배포 도구에 필요한 baseline 인벤토리를 복구할 때에는 release.json의 주 서비스 7개만 추리고 namespace/deployment/container를 현재 상태와 대조한다. source checkout·네이티브 빌드·현재 이미지·권한·회귀 검증도 별도로 필요하다.
