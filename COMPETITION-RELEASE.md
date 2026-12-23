# Commerce integration candidate

Based on the uploaded source. Customer navigation is separated from the intelligence lab; live catalogue recommendations precede shortcuts; new storefront hero and overlay cart. Existing food imagery is reused and illustrative. Existing backend and optimization algorithms are unchanged.

Validation: 102 backend tests passed before and after edits. App.tsx syntax transpilation passed. Full frontend build and browser verification blocked by unavailable npm dependencies in the build environment. Live MCP, official 40-intent evaluation, semantic and security suites and deployment must be rerun before submission. This is not a certified final release.

Windows: extract to a fresh directory, copy your existing private .env locally (never commit it), create a Python 3.12 environment, install requirements, start uvicorn app:app --host 127.0.0.1 --port 8000. In frontend-studio run npm ci, npm run build, npm run dev. Use the URL printed by Vite. Dockerfile already builds frontend-studio. Preserve the original project and database separately.
