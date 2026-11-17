# Web Standard Project

## Goal
Maintain one framework-independent UI design standard for web applications under /ai.

## Supported applications
bali, canggu, gimpo, pangyo, samsung, seongnam, seoul, tashkent.
Skip components without a web UI.

## Rules
1. Preserve application functionality, API contracts, storage, authentication and infrastructure.
2. Other repositories may be changed only within the user-authorized web UI scope. The current session authorizes the eight applications above.
3. Keep shared source in src/, library mappings in integrations/element-plus/, and project bridges in integrations/projects/.
4. Support system, Light and Dark themes. Keep geometry-sensitive editor and mobile behavior local.
5. Build generated assets with python3 scripts/build.py; do not edit dist or vendored copies manually.
6. Use scripts/integrate.py --check to inspect, --apply only for the authorized web scope.
7. Never read or modify credentials, env files or production data. The user has now authorized production deployment of the web changes; preserve runtime settings and data volumes.
8. Validate scope, build, component behavior, themes, mobile and existing application regressions.
9. Production deployment is authorized in this session, including scoped GitOps commits/pushes and web image publication. Preserve unrelated changes.
10. Record validation limitations and changed files.
