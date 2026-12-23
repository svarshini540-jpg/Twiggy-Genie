# Twiggy Genie v10.0.0 — release notes

Released code: `3657b53`, tag `v10.0.0`, 23 December 2026. Public deployment: https://twiggy-genie-aywl.onrender.com.

## Changes since v7.6.3

- Replaced the legacy frontend with the React/TypeScript `frontend-studio` commerce experience.
- Added Food Decision Twin, conversational what-if exploration, personalized group allocation, group selection, savings and temporal recovery modules.
- Added illustrative dish assembly, ingredient photographs and nutrition estimates.
- Added constraint-aware search recovery and expanded regression/security coverage.
- Updated Docker to build the active frontend; excluded legacy frontends, local databases, secrets and backups from release tracking.

## Installation and deployment

Follow README.md for local setup. Docker builds the frontend using Node 22 and runs the Python 3.12 backend. Configure LLM_API_KEY privately, LLM_MODEL, LLM_BASE_URL, PUBLIC_URL, MCP_INTERNAL_URL, DB_PATH, PORT and SIMULATED_MEAL_HOURS. For Render use the public HTTPS service URL, internal MCP URL `http://127.0.0.1:10000/mcp`, PORT=10000 and DB_PATH=/app/twiggy_official.db. Set SIMULATED_MEAL_HOURS=0 for benchmark parity. Never commit `.env` or a live database.

## Verification

Final staged local source: 104 regression tests passed. Production health: healthy, version 10.0.0, connected database, 120 restaurants and 3,000 dishes. Both environments executed all 40 intents with zero reported execution errors and zero detected constraint violations. Strict heuristic semantic score: 85% (34 pass, 6 partial). Production median latency: 967 ms. Security: 26 passed, 0 failed, 1 skipped, 0 errors. See COMPETITION-RELEASE.md for evidence and qualifications.

## Known limitations

Confirmation expiry timed test remains skipped. API cost is unmeasured. Semantic results are heuristic and require transcript review. Group assignments are not preserved after ordinary cart edits; replan before checkout. Preference matching is lexical; plans can repeat dishes and solver time limits can restrict results. Full diversity-aware group optimization and conversational individual-group planning are not claimed. Food imagery, nutrition, combo metadata, ETA and delivery lifecycle are illustrative or simulated. No cross-contact guarantee. Free-tier storage may be ephemeral. Frontend code splitting is partial. Dataset redistribution permission must be confirmed. Preliminary credential scans do not replace comprehensive security review.
