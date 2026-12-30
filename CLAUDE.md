# web-standard

@AGENTS.md

공통 규칙: `/ai/CLAUDE.md`(자동 적용) · 현재 상태: [docs/STATUS.md](docs/STATUS.md)

## 빠른 명령
- 검증: `npm run check`
- 생성물 빌드: `npm run build` (= `python3 scripts/build.py`)
- 표준 검사: `/ai/scripts/hub check web-standard`

## Claude 전용 주의
- `scripts/integrate.py`와 `scripts/sync-server.py`는 저장소 위치 기준 `../<app>` 경로를 본다. worktree(`/ai/.worktrees/...`)에서 실행하면 소비 앱을 찾지 못하므로 `npm run check`는 `/ai/web-standard` 체크아웃에서 돌린다.
