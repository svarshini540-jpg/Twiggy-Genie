# Competition release evidence — v10.1.0

India AI Open · Round 2 · AI Engineer (Build)

Live: https://twiggy-genie-aywl.onrender.com

Source: https://github.com/svarshini540-jpg/Twiggy-Genie

Code release: tag `v10.1.0`, commit `834bae9` (documentation may follow in later commits).

## Requirements and evidence

| Area | Implementation / evidence |
|---|---|
| Official catalogue | 120 restaurants, 3,000 dishes, original IDs and 40 intents |
| Account and profile | Signup/login, diet, allergens, city, budget, address |
| MCP | Eight authenticated Streamable HTTP tools; fresh evaluation token endpoint |
| Commerce | Search, menu, cart, preview, placement, tracking, cancellation |
| Agent | Hybrid routing, LLM fallback, contextual memory and streaming |
| Safety | Deterministic constraints, ownership, confirmation and high-value acknowledgement |
| Evaluation | All 40 supplied intents executed locally and in production; exceeds 25-intent minimum |
| Deployment | Public repository and Render HTTPS service; health reports v10.1.0 |
| Novelty | Read-only Pareto decision twin, personalized MILP group planning, constraint-aware recovery |

This is a developer evidence mapping, not organizer certification.

## Final evidence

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

111 local regression tests passed. Production health confirmed v10.1.0 and the complete catalogue. See [BENCHMARKS.md](BENCHMARKS.md), [INNOVATION.md](INNOVATION.md) and [SECURITY.md](SECURITY.md). The release is a simulated commerce service. No official judge score, measured API cost or guaranteed availability is claimed.

## Demo and submission

Show constrained discovery, Decision Twin, group optimization, catalogue recovery, preview and explicit consent, simulated tracking and evaluation evidence. Use actual screen recordings. Verify organizer requirements, dataset redistribution permission and demo duration before submitting. Free-tier cold starts may exceed 50 seconds; storage may be ephemeral. Nutrition, imagery, delivery and meal schedules are illustrative or simulated. No real payment or delivery occurs.
