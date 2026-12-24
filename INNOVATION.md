# Innovation and design rationale

Twiggy Genie treats food commerce as a constrained decision problem rather than an unconstrained chatbot. Its contribution is the integration of the following techniques into a single authenticated commerce workflow; no claim of worldwide first invention or research novelty is made.

| Capability | Method | User benefit |
|---|---|---|
| Hybrid agent | Deterministic routes with Gemini fallback | Bounded tool authority and language flexibility |
| Decision Twin | Nondominated price, ETA and rating vectors | Compare trade-offs without changing the cart |
| Counterfactual exploration | Flexible budget/time changes under hard account constraints | Explain what would make a request feasible |
| Group Dining | SciPy MILP with individual assignments, fairness and diversity | Joint meal allocation under shared constraints |
| Catalogue recovery | Geographic checks, lexical category matching and ranked alternatives | Explain missing options rather than silently relax restrictions |
| Independent audit | Static CSV feasibility checks | Separate catalogue limitations from execution errors |
| Safe commerce | Authenticated MCP, snapshot-based confirmation and deterministic guards | Separate recommendation from transaction authority |

## Evidence and boundaries

The production evaluation executed 40 supplied intents with no reported execution failures or detected constraint violations. The strict semantic audit passed 34, with six partials. The independent audit and updated transcripts demonstrate geographic limitations and relevant recovery, not universal task success. Preference and category matching are heuristic; solver time limits and repeated dishes remain possible. No controlled comparison against competing systems or formal novelty search was performed.
