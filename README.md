# Twiggy Genie v3 — Official Dataset Edition

Uses the supplied official JSON/CSV catalogue and 40 intents, unchanged in data/. `seed.py` validates and adapts fields in memory; SQLite stores user state. Original IDs are preserved. Restaurant descriptions are excluded from search results to avoid injected instructions. ETA uses straight-line distance and a city-centre fallback when coordinates are absent; this is an estimate, not address geocoding.

## Windows setup
```
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```
Set LLM_API_KEY in .env. Use the new DB_PATH=twiggy_official.db to avoid incompatible old carts. Run `python seed.py`, `python -m pytest -q`, `python -m uvicorn app:app --port 8000`. Open http://127.0.0.1:8000 and create a new account.

## MCP
POST /api/eval/token with JSON {"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}. Use returned token as Authorization: Bearer TOKEN in an MCP Streamable HTTP client at /mcp. Eight tools are exposed. Never commit .env or database files.

## Evaluation
With the server running, execute `python evaluations.py`. Runs all 40 official prompts through Genie with fresh users and saves transcripts, cart and order evidence, measured latency and tool calls. Automatic checks cover cart safety, budget and premature orders. Semantic task success and cost are not measured; review transcripts and extend scoring before submission. No live results claimed. Unit tests: 31 passed locally; MCP SDK unavailable in build environment, so live integration is unverified.

## Limitations
SQLite and vanilla JS retained. No PostgreSQL migration, React rewrite, full official scoring, address geocoding or verified deployment. MCP auth fix is included but needs live verification. Temporary natural-language constraints are not fully enforced in code. This is an integration build, not a final competition submission.
