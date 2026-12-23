# Twiggy Genie 10.0 RC1
Consolidated from the supplied complete archive and subsequent patches through v9.6.2. Includes explicit group selection with server-side guest validation, atomic cart insertion, evaluator evidence import, lazy loading of group and evaluator views, and Docker build targeting frontend-studio.

## Local setup (PowerShell)
Extract into a NEW folder. Use Python 3.12 and compatible Node 22+; copy .env.example to .env and configure your own key. Do not publish .env.

```
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
Copy-Item .env.example .env
```
Edit .env, then run `python -m uvicorn app:app --host 127.0.0.1 --port 8000`. In a second terminal run `cd frontend-studio; npm ci; npm run build; npm run dev`. Open localhost:5174. Docker builds the same frontend. For Render configure PUBLIC_URL, MCP_INTERNAL_URL, PORT and DB_PATH appropriately; free storage is ephemeral.

## Verification
102 unit tests passed in assembly environment; Python syntax checked. Frontend compilation, authenticated live MCP, group endpoint integration, full official/semantic/security evaluations and Docker deployment must be verified on target environment. The assembly environment lacks MCP and installed frontend dependencies. No final benchmark score is claimed. Run evaluations.py, semantic_evaluation.py and security_evaluation.py against the running server; import official_eval_results.json in Evaluator. Review actual transcripts. Group checkout validates guest restrictions at selection; later ordinary cart edits do not preserve guest assignments. Replan after edits. No order is placed by group selection. No guarantee of cross-contact safety. Serving hours, delivery tracking, combo metadata and food images are illustrative/simulated where indicated. Preference scores are heuristic. Group diversity-aware MILP, full group counterfactual optimization, duplicate-plan consolidation and conversational individual-group planning remain unimplemented. Code splitting is partial. Verify dataset redistribution rights before public release.
