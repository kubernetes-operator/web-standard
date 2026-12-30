# STATUS — web-standard
갱신: 2026-12-30 · 역할: integrator · 브랜치: feature/standardize-2026-12

## 현재
- v0.4.0: 7개 앱 공통 UI·계정·서버 페이지 권한 적용 및 운영 배포 완료(2026-11-22, 이미지 태그 `7371e8243124`, [docs/platform-release.md](platform-release.md)).
- 최초 로그인 변경 강제 공통 계약 완료(808a4a0): 공통 변경 전용 화면·서버 거부 응답 계약, Python·Node 소비자 테스트, 신규 로컬 계정의 변경 의무·변경 전 접근 차단·변경 후 재로그인 격리 검증(구 표준 체크리스트 2건 [x]).

## 다음
- [ ] `npm run check` FAIL 해소: `integrate.py --check`가 NEEDS INTEGRATION 보고 — `gimpo/frontend/src/views/EtcdView.vue`, `samsung/operator/k8s_traffic_operator/dashboard/app.py`. 원인(소비 앱 쪽 변경 vs 공통 원본 변경) 확인 후 해당 앱에 `--apply`(건별 승인).
- [ ] 최초 변경 공통 계약 테스트 유지: `tests/test_contract.py`·`test_access.py`·`test_bootstrap.py`와 `tests/first_login_services/run.sh`를 공통 원본(`src/`, `dist/server/`) 변경마다 재실행([docs/auth-standard.md](auth-standard.md)).
- [ ] 소비자 회귀: 공통 UI 갱신 후 bali·canggu·gimpo 등 소비 앱의 계정·페이지 권한·테마·모바일·로그아웃 회귀 확인(각 앱 STATUS 항목과 연동, [docs/validation.md](validation.md)).
- [ ] 미검증 범위 보강: Chromium 외 브라우저, iOS/Android 실기기([docs/validation.md](validation.md) 34행).
- [ ] Seongnam 전체 단위 검사의 기존 실패 2건 추적(원본에서도 재현, README "검증 범위").
- [ ] v0.4.0 태그 발행(library 릴리스 단위, 승인 필요). CHANGELOG 신설 검토(현재 이력은 `docs/platform-release.md`·`docs/releases/`).
- [ ] 초기 배포 문서(`docs/deployment.md`, `validation.md`, `production-release.json`)를 이력으로 표시 정리.

## 막힘
- 로컬 main이 origin/main보다 1커밋 앞섬(808a4a0 최초 로그인 계약) — main push는 사용자 승인 필요.

## 최근 검증
- 2026-12-30 `npm run check` (/ai/web-standard, main 808a4a0) → FAIL: build --check OK, integrate --check NEEDS INTEGRATION 2건(위 "다음" 1번). unittest는 미도달 NOT RUN.
- 2026-12-30 `/ai/scripts/hub check web-standard --at /ai/.worktrees/web-standard-standardize` → PASS (오류 0, 경고 0)
