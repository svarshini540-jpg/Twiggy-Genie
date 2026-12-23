# Twiggy Genie | Decision Intelligence for Food Commerce

**Good food. Smarter choices.**

An authenticated, constraint-aware food commerce platform built for India AI Open, Round 2 — AI Engineer (Build). Twiggy Genie combines conversational AI, deterministic transaction safeguards and mathematical decision optimization to help users discover, compare and order meals.

[Live application](https://twiggy-genie-aywl.onrender.com) · [Source repository](https://github.com/svarshini540-jpg/Twiggy-Genie) · [Architecture](ARCHITECTURE.md) · [Evaluation evidence](COMPETITION-RELEASE.md) · [Release notes](RELEASE-v10.md)

## Why Twiggy Genie?

Food discovery is a constrained decision problem: a recommendation must account for dietary restrictions, declared allergens, affordability, restaurant availability and delivery time. Group dining adds competing individual preferences. A conversational model alone should not be entrusted with transaction authorization or constraint enforcement.

Twiggy Genie separates recommendation intelligence from commerce execution. It uses a hybrid agent for intent handling, read-only optimization for decision support, and authenticated commerce tools for state changes.

## Core capabilities

| Capability | Implementation |
|---|---|
| Genie assistant | Hybrid deterministic routing and Gemini LLM fallback; streaming conversation and bounded contextual memory |
| Food Decision Twin | Pareto comparison of price, estimated ETA and rating; read-only what-if analysis |
| Group Dining | Mixed-integer linear programming (MILP) for individual guest assignments, shared budgets and preference trade-offs |
| Search recovery | Constraint-aware diagnosis and alternative suggestions without silently relaxing account restrictions |
| Smart Savings | Catalogue-based comparisons of comparable dish names |
| Craving Recovery | Optional simulated meal windows and future availability exploration |
| Commerce experience | React storefront, catalogue, cart, order preview, simulated tracking and cancellation |
| Ingredient intelligence | Illustrative ingredient assembly and estimated nutritional ranges |
| Evaluator Studio | Import and inspect evaluation evidence |

## Architecture

```mermaid
flowchart TD
    U[React / TypeScript storefront] --> A[FastAPI application]
    A --> G[Hybrid Genie agent]
    A --> D[Read-only decision intelligence]
    G --> L[Gemini fallback]
    G --> M[Authenticated MCP client]
    E[External MCP client] --> T[Streamable HTTP MCP server]
    M --> T
    T --> C[Commerce service and deterministic guards]
    A --> C
    D --> S[Official catalogue]
    C --> S
    C --> B[(SQLite user state)]
```

The diagram is conceptual; see [ARCHITECTURE.md](ARCHITECTURE.md) for boundaries and optimization details.

## Measured performance — v10.0.0

Reported developer-run evaluations, 23 December 2026. The same 40 supplied intents were evaluated locally and against the deployed service.

| Metric | Local | Render production |
|---|---:|---:|
| Cases executed | 40 | 40 |
| Execution failures | 0 | 0 |
| Detected constraint violations | 0 | 0 |
| Semantic pass / partial / fail | 34 / 6 / 0 | 34 / 6 / 0 |
| Strict heuristic semantic pass rate | 85% | 85% |
| Median latency | 617.5 ms | 967 ms |
| Mean latency | 670.975 ms | 1067.15 ms |
| Mean tool calls | 1.15 | 1.15 |
| Security pass / fail / skip / error | 26 / 0 / 1 / 0 | 26 / 0 / 1 / 0 |

**104 local regression tests passed** in the final staged-source run (5.04 s). Production health reported version 10.0.0, connected database, 120 restaurants and 3,000 dishes. The production frontend was observed in a browser.

Execution success is not semantic task success. The semantic score is a conservative internal heuristic, not an official competition score. API cost was not measured. Latency is workload-specific and does not guarantee cold-start performance. See [evaluation details](COMPETITION-RELEASE.md).

## Quick start (Windows PowerShell)

Prerequisites: Python 3.12, Node.js 22.12+ (or compatible newer release), npm, Git and a supported Gemini API key.

```powershell
git clone https://github.com/svarshini540-jpg/Twiggy-Genie.git
cd Twiggy-Genie
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set your private `LLM_API_KEY` in `.env`. Never commit credentials. For benchmark parity set `SIMULATED_MEAL_HOURS=0`.

```powershell
python seed.py
python -m pytest -q
cd frontend-studio
npm ci
npm run build
cd ..
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and create an account. For frontend development, run `npm run dev -- --port 5174` inside `frontend-studio` while the backend runs.

## MCP integration

Endpoint: `https://twiggy-genie-aywl.onrender.com/mcp` (Streamable HTTP).

Obtain a fresh evaluation identity using `POST /api/eval/token` with a profile such as:

```json
{"diet":"veg","allergens":["peanut"],"city":"Bengaluru","budget":500}
```

Use the returned token as `Authorization: Bearer TOKEN` in an MCP-compatible client. Discover tool schemas using MCP `tools/list`. The eight tools are `search_restaurants`, `get_menu`, `add_to_cart`, `view_cart`, `preview_order`, `place_order`, `track_order` and `cancel_order`. External clients must obtain human consent before placement; a confirmation token is not itself proof of human consent.

## Reproduce evaluation

With the server running, in another PowerShell terminal:

```powershell
$env:BASE_URL="http://127.0.0.1:8000"
python evaluations.py
python semantic_evaluation.py
python security_evaluation.py
```

Use the production base URL to repeat the cloud evaluation. Inspect the generated JSON reports locally; avoid publishing tokens or private transcripts. Import execution evidence into Evaluator Studio.

## Deployment and limitations

The multi-stage Dockerfile builds `frontend-studio` and serves its compiled assets through FastAPI. The Render deployment uses environment-managed secrets and SQLite. Free-tier storage may be ephemeral and idle services may cold-start. The supplied catalogue covers six cities; ETA is estimated from distance and preparation time, not live traffic or address geocoding. Food images, ingredient metadata, nutrition and order lifecycle are illustrative or simulated. Declared allergen filtering does not guarantee cross-contact safety. Meal-hour simulation is disabled in the reported benchmark. Group plans must be recalculated after ordinary cart edits. Dataset redistribution rights should be confirmed with the organizers; no blanket license is asserted here.
