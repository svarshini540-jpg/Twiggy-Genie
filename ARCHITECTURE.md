# Technical architecture — Twiggy Genie v10.1.0

## System boundaries

React/TypeScript/Vite provides the storefront and intelligence views. FastAPI serves the frontend, REST routes and streaming chat. The hybrid agent uses an authenticated Streamable HTTP MCP client; external MCP clients enter through the same server. Browser cart operations use the shared commerce service. Read-only decision modules have no independent order-placement authority. SQLite stores accounts, cart state, confirmation snapshots, orders and contextual memory. Docker builds the frontend and Python runtime in separate stages.

## Data and identity

The supplied JSON/CSV catalogue contains 120 restaurants and 3,000 dishes in Bengaluru, Mumbai, Delhi, Hyderabad, Chennai and Pune. The seed adapter validates unique IDs and restaurant references, maps diet/spice/coordinate fields and preserves original IDs. Separate combo and meal-schedule metadata provide illustrative enrichment. Restaurant descriptions are excluded/replaced in search results to reduce prompt-injection exposure. Passwords use salted scrypt; opaque bearer tokens identify users. Cart and order operations are scoped by user.

## Agent and transaction sequence

```mermaid
sequenceDiagram
    actor User
    participant Genie
    participant MCP
    participant Commerce
    User->>Genie: Request meal
    Genie->>MCP: Search / menu
    MCP->>Commerce: Validate profile and retrieve options
    Commerce-->>Genie: Eligible catalogue evidence
    Genie-->>User: Recommendations or clarification
    User->>Genie: Select item
    Genie->>MCP: Add to cart
    User->>Genie: Request checkout
    Genie->>MCP: Preview order
    MCP-->>Genie: Confirmation snapshot or high-value challenge
    Genie-->>User: Present total and request consent
    Note over User,Genie: High-value orders require additional acknowledgement
    User->>Genie: Explicit placement confirmation
    Genie->>MCP: Place with valid confirmation ID
    MCP->>Commerce: Revalidate and consume snapshot atomically
    Commerce-->>User: Order result via Genie
```

The deterministic route handles common intents; Gemini is a fallback for language understanding. Tool permissions, duplicate-call suppression and explicit confirmation logic limit model authority. Cart/profile changes invalidate pending confirmation state. Checkout uses a transaction, snapshot comparison, expiry and one-time consumption. High-value orders above INR 2,000 require additional acknowledgement before placement confirmation. External clients must implement human consent themselves. Tracking is derived from elapsed time; cancellation is limited to eligible lifecycle states.

## Food Decision Twin

For eligible catalogue rows, minimize the vector `(price, ETA, 5 - rating)`. A row is Pareto dominated if another is no worse on every objective and strictly better on at least one. The implementation deduplicates equal objective vectors and returns nondominated rows. Hard account restrictions and remaining budget are enforced before flexible what-if analysis. If a requested soft budget or ETA is infeasible, the twin computes additional budget/time requirements within the hard cap. Future availability and lexical substitutes are separate evidence. No cart mutation occurs.

## Personalized group optimization

For each open restaurant, create binary assignment variables `x[i,d]` for eligible guest-dish pairs. Each guest receives one serving. Ineligible diet/allergen pairs are excluded; individual price and ETA limits are checked before optimization. The total price constraint is `sum(price[d] * x[i,d]) <= group_budget`, with prices represented in cents. Maximum ETA and minimum preference satisfaction are auxiliary variables. SciPy MILP solves economical, fastest and balanced objectives separately. Balanced mode combines preference, fairness, cost, ETA and rating, with a diversity objective encouraging distinct dishes. Repeated dishes remain possible. Preference matching is lexical and heuristic, not learned satisfaction. Solver time limits mean optimality across all possible plans is not guaranteed. Group selection is server-validated and atomically inserts a batch into an empty cart; it does not place an order. Subsequent ordinary cart edits do not retain guest assignments.

## Catalogue-aware recovery and independent audit

Recovery distinguishes global catalogue matches from city-specific availability and checks hard dietary, allergen and budget restrictions. Category recognition and alternative relevance are name-based heuristics. Similar restaurant names are suggestions only; a fresh compatible menu must be retrieved before selection. Recovery does not mutate the cart. The independent `feasibility_audit.py` reads the CSV catalogue directly, without relying on agent search results. Its static matching rules and availability flags are not a complete live feasibility oracle.

## Interface reference

| Interface | Purpose |
|---|---|
| GET /health | Service version, database and catalogue counts |
| POST /api/signup, /api/login | Account creation and authentication |
| GET /api/profile; PUT /api/profile | Profile retrieval and update |
| POST /api/eval/token | Fresh evaluation identity |
| POST /api/chat | Streaming assistant |
| POST /api/catalogue | Catalogue discovery |
| POST /api/decision-twin | Read-only single-meal simulation |
| POST /api/group-twin | Group optimization |
| POST /api/group-select | Validated group cart selection |
| POST /api/tools/{name} | Shared commerce operations |
| GET /api/orders | User order history |
| /mcp | Authenticated Streamable HTTP MCP |

MCP tool signatures are discoverable through `tools/list`; consult FastAPI `/docs` for REST schemas. The tools are search_restaurants, get_menu, add_to_cart, view_cart, preview_order, place_order, track_order and cancel_order.

## Safety boundaries and residual risks

Account restrictions are deterministic; model text and catalogue descriptions are untrusted. Listed allergens do not establish real-world cross-contact safety. Temporary language constraints are not equivalent to a formal proof of enforcement for every possible prompt. The executed security suite covers authentication, ownership, replay, cart changes, budget, diet/allergens, high-value acknowledgement and selected injection scenarios; it is not a comprehensive penetration test. Confirmation expiry passed locally; the production suite skipped this timed test. SQLite persistence on the free cloud service is not guaranteed. Nutrition, food imagery, ETA, meal schedules and delivery stages are estimates or simulations. See COMPETITION-RELEASE.md for measured evidence.

## Physical database model

The SQLite runtime database contains six tables.

```mermaid
erDiagram
    USERS ||--o{ CART : owns
    USERS ||--o{ CONFIRMATIONS : requests
    USERS ||--o{ ORDERS : places
    USERS ||--o| AGENT_MEMORY : retains
    USERS ||--o| HIGH_ACK : acknowledges

    USERS {
        TEXT id PK
        TEXT email UK
        TEXT password
        TEXT profile
        TEXT token UK
    }

    CART {
        TEXT uid PK
        TEXT dish PK
        INTEGER qty
    }

    CONFIRMATIONS {
        TEXT id PK
        TEXT uid
        TEXT snapshot
        REAL expires
        INTEGER used
    }

    ORDERS {
        TEXT id PK
        TEXT uid
        TEXT snapshot
        REAL created
        INTEGER cancelled
    }

    AGENT_MEMORY {
        TEXT uid PK
        TEXT payload
        TEXT profile
        REAL updated
    }

    HIGH_ACK {
        TEXT uid PK
        TEXT snapshot
        REAL expires
    }
```

The cart uses a composite primary key (uid, dish).
User relationships are logical application-level relationships;
the current SQLite schema does not declare SQL foreign keys.

Restaurant and dish catalogue records are supplied separately
from the six runtime state tables.

Confirmation snapshots, expiry timestamps and consumed-state
flags support transaction validation and replay protection.

## Architectural trade-offs

| Decision | Benefit | Limitation |
|---|---|---|
| SQLite | Lightweight transactional storage | Limited horizontal scalability and ephemeral cloud storage |
| Hybrid AI routing | Predictable common-intent execution | Rule coverage is finite |
| Gemini fallback | Flexible language understanding | External latency, quotas and model uncertainty |
| MCP | Standardized authenticated tool interface | Additional protocol overhead |
| MILP optimization | Explicit mathematical constraints | Solver time limits and heuristic preference scores |
| Pareto analysis | Transparent multi-objective alternatives | Depends on available catalogue evidence |
| Deterministic safeguards | Reduced reliance on model compliance | Requires explicit policy maintenance |
| Render deployment | Accessible containerized deployment | Cold starts and free-tier persistence limitations |

Future production work includes PostgreSQL, database-level
referential constraints, durable sessions, distributed locking,
observability and persistent infrastructure.

