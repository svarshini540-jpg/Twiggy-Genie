# Twiggy Genie | Decision Intelligence for Food Commerce

**Good food. Smarter choices.**

An authenticated, constraint-aware food commerce platform built for India AI Open, Round 2 — AI Engineer (Build). Twiggy Genie combines conversational AI, deterministic transaction safeguards and mathematical decision optimization to help users discover, compare and order meals.

[Live application](https://twiggy-genie-aywl.onrender.com) · [Source repository](https://github.com/svarshini540-jpg/Twiggy-Genie) · [Architecture](ARCHITECTURE.md) · [Benchmarks](BENCHMARKS.md) · [Innovation](INNOVATION.md) · [Security](SECURITY.md) · [Release](COMPETITION-RELEASE.md)

## Why Twiggy Genie?

Food discovery is a constrained decision problem: a recommendation must account for dietary restrictions, declared allergens, affordability, restaurant availability and delivery time. Group dining adds competing individual preferences. A conversational model alone should not be entrusted with transaction authorization or constraint enforcement.

Twiggy Genie separates recommendation intelligence from commerce execution. It uses a hybrid agent for intent handling, read-only optimization for decision support, and authenticated commerce tools for state changes.

## Core capabilities

| Capability | Implementation |
|---|---|
| Genie assistant | Hybrid deterministic routing and Gemini LLM fallback; streaming conversation and bounded contextual memory |
| Food Decision Twin | Pareto comparison of price, estimated ETA and rating; read-only what-if analysis |
| Group Dining | Mixed-integer linear programming (MILP) for individual guest assignments, shared budgets, preference trade-offs and diversity-aware balanced allocation |
| Search recovery | Catalogue-aware geographic diagnosis, category-sensitive alternatives and similar restaurant suggestions without silently relaxing account restrictions |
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

## Measured performance — v10.1.0

Developer-run evaluation, 24 December 2026; release commit `834bae9`.

| Metric | Local | Render production |
|---|---:|---:|
| Intent executions | 40 | 40 |
| Execution failures | 0 | 0 |
| Detected constraint violations | 0 | 0 |
| Semantic pass / partial / fail | 34 / 6 / 0 | 34 / 6 / 0 |
| Strict heuristic pass rate | 85% | 85% |
| Median latency (ms) | 306.5 | 1038 |
| Mean latency (ms) | 326.075 | 1105.225 |
| Mean tool calls | 1.15 | 1.15 |
| Security pass / fail / skip / error | 27 / 0 / 0 / 0 | 26 / 0 / 1 / 0 |
| Security elapsed (s) | 313.14 | 47.45 |

111 local regression tests passed (2.90 s). Production health reported v10.1.0, 120 restaurants and 3,000 dishes. The local expiry test passed; production skipped that timed check. Execution success is not task success. The 85% semantic rate is an internal heuristic, not an official score. API cost is unmeasured. See [BENCHMARKS.md](BENCHMARKS.md) for evidence and limitations.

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
$env:TEST_CONFIRMATION_EXPIRY="0"
python security_evaluation.py
```

Use the production base URL to repeat the cloud evaluation. Inspect the generated JSON reports locally; avoid publishing tokens or private transcripts. Import execution evidence into Evaluator Studio.

## Deployment and limitations

The multi-stage Dockerfile builds `frontend-studio` and serves its compiled assets through FastAPI. The Render deployment uses environment-managed secrets and SQLite. Free-tier storage may be ephemeral and idle services may cold-start. The supplied catalogue covers six cities; ETA is estimated from distance and preparation time, not live traffic or address geocoding. Food images, ingredient metadata, nutrition and order lifecycle are illustrative or simulated. Declared allergen filtering does not guarantee cross-contact safety. Meal-hour simulation is disabled in the reported benchmark. Group plans must be recalculated after ordinary cart edits. Dataset redistribution rights should be confirmed with the organizers; no blanket license is asserted here.

## Evaluator access

Live application:
https://twiggy-genie-aywl.onrender.com

Dedicated demonstration account:

- Email: evaluator@twiggygenie.example
- Password: TwiggyDemo2026!
- City: Chennai
- Dietary preference: Vegetarian
- Declared allergen: Peanut
- Maximum budget: INR 500

These credentials are intended for public demonstration only.
The account has no administrative privileges.
Evaluators can also create a separate account through signup.

Demo account availability depends on database persistence.
Fresh evaluation identities are available through POST /api/eval/token.

## Feature implementation status

| Feature | Status |
|---|---|
| User registration and authentication | Implemented |
| User profile and dietary preferences | Implemented |
| Per-user data isolation | Implemented |
| Official catalogue integration | Implemented |
| Eight required MCP commerce tools | Implemented |
| Streamable HTTP MCP transport | Implemented |
| Natural language AI assistant | Implemented |
| Streaming conversation | Implemented |
| Contextual memory | Implemented, bounded |
| Dietary and declared allergen filtering | Implemented |
| Budget enforcement | Implemented |
| Explicit order confirmation | Implemented |
| High-value order acknowledgement | Implemented |
| Confirmation expiry and replay protection | Implemented |
| Prompt injection safeguards | Implemented, tested scenarios |
| Food Decision Twin | Implemented |
| Pareto multi-objective optimization | Implemented |
| MILP group dining optimization | Implemented |
| Individual guest constraints | Implemented |
| Fairness-aware meal allocation | Implemented |
| Catalogue-aware recovery | Implemented |
| Smart Savings | Implemented |
| Craving Recovery | Implemented, optional simulation |
| Ingredient visualization | Illustrative |
| Nutritional information | Estimated |
| Delivery ETA | Estimated |
| Order lifecycle and tracking | Simulated |
| Evaluator Studio | Implemented |
| Real payment gateway | Not implemented |
| Real restaurant inventory integration | Planned |
| Voice ordering | Not implemented |
| Durable distributed infrastructure | Planned |

## AI usage and development transparency

### AI tools used

- ChatGPT: AI-assisted software development.
- Google Gemini: Runtime language understanding and
  conversational fallback within the application.

### Development assistance

| Development area | AI assistance |
|---|---|
| Requirements analysis | Interpretation and implementation planning |
| Architecture | Design suggestions and technical trade-off discussions |
| Backend | Code generation, review and debugging assistance |
| Frontend | React component generation and interface refinement |
| MCP integration | Tool interface and authentication troubleshooting |
| Decision Twin | Algorithm design and implementation assistance |
| Group optimization | MILP formulation and implementation assistance |
| Security | Guardrail design and test generation assistance |
| Evaluation | Evaluation scripts and result interpretation |
| Deployment | Docker, Git and Render troubleshooting |
| Documentation | Technical writing and documentation assistance |

### Developer involvement

Development followed an iterative human-AI collaboration process.
The developer selected the project direction, reviewed design
alternatives, executed implementation steps, tested functionality,
reported failures, reviewed outputs and managed version control
and deployment.

AI-generated suggestions and code were incorporated during
development. The reported benchmark results are based on executed
tests, not AI-generated performance estimates.

AI assistance does not replace independent understanding,
validation or responsibility for the submitted implementation.

