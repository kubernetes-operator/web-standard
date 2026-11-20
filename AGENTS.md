# Web Standard Project

## Goal
Maintain one framework-independent UI design standard for web applications under /ai.

## Supported applications
bali, canggu, gimpo, samsung, seongnam, seoul, tashkent.

Explicit exclusion: /ai/pangyo. Do not modify, build, publish, push or deploy it. Preserve any prior pending changes.
Skip components without a web UI.

## Rules
1. Preserve application functionality, API contracts, storage, authentication and infrastructure.
2. Other repositories may be changed only within the user-authorized platform scope. The current goal additionally authorizes account creation, page authorization and password confirmation with server-side enforcement; preserve existing contracts and add migrations for additive persistence changes. The current session authorizes the seven applications above.
3. Keep shared source in src/, library mappings in integrations/element-plus/, and project bridges in integrations/projects/.
4. Support system, Light and Dark themes. Keep geometry-sensitive editor and mobile behavior local.
5. Build generated assets with python3 scripts/build.py; do not edit dist or vendored copies manually.
6. Use scripts/integrate.py --check to inspect, --apply only for the authorized web scope.
7. Never read or modify credentials, env files or production data. The user has now authorized production deployment of the web changes; preserve runtime settings and data volumes.
8. Validate scope, build, component behavior, themes, mobile and existing application regressions.
9. Production deployment is authorized in this session, including scoped GitOps commits/pushes and web image publication. Preserve unrelated changes.
10. Record validation limitations and changed files.
