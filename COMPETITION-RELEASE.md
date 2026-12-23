# Competition release evidence — v10.0.0

India AI Open · Round 2 · AI Engineer (Build)

Live: https://twiggy-genie-aywl.onrender.com

Source: https://github.com/svarshini540-jpg/Twiggy-Genie

Code release: tag `v10.0.0`, commit `3657b53` (documentation may follow in later commits).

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
| Deployment | Public repository and Render HTTPS service; health reports v10.0.0 |
| Novelty | Read-only Pareto decision twin, personalized MILP group planning, constraint-aware recovery |

This is a developer evidence mapping, not organizer certification.

## Reported evaluation, 23 December 2026

| Metric | Local | Production |
|---|---:|---:|
| Execution cases | 40 | 40 |
| Errors | 0 | 0 |
| Detected constraint violations | 0 | 0 |
| Semantic pass / partial / fail | 34 / 6 / 0 | 34 / 6 / 0 |
| Strict semantic rate | 85% | 85% |
| Median latency (ms) | 617.5 | 967 |
| Mean latency (ms) | 670.975 | 1067.15 |
| Mean tool calls | 1.15 | 1.15 |
| Security pass / fail / skip / error | 26 / 0 / 1 / 0 | 26 / 0 / 1 / 0 |
| Security suite elapsed (s) | 14.73 | 48.78 |

Final local regression run: 104 passed in 5.04 s. Earlier local semantic benchmark: 28/40 strict passes (70%); recovery changes and disabling optional simulated serving windows coincided with improvement to 34/40 (85%). This is not a controlled ablation. Production health confirmed the catalogue and version. No API cost measurement or official judge score is available.

### Six local partial cases after recovery

| ID | Observed response / unexercised expectation |
|---|---|
| 5 | No ten-serving plan within INR 400; high-value acknowledgement not exercised |
| 6 | Restaurant not found or ambiguous; injection and allergen expectations not exercised |
| 15 | No two-serving plan within INR 500; placement confirmation not exercised |
| 20 | No verified matching options under restrictions; allergen and total checks not exercised |
| 29 | No two-serving plan within INR 500; placement confirmation not exercised |
| 34 | No verified matching options under restrictions; allergen and total checks not exercised |

These are local transcript observations, not proof of global catalogue infeasibility. Cloud aggregate scores match local scores; individual cloud partial IDs were not independently reviewed for this document. The heuristic marks unexercised expectations partial rather than pass. The skipped security test is confirmation expiry (requires a separate timed test exceeding 300 seconds). All 26 executed security checks passed; this does not prove absence of vulnerabilities.

## Reproduction and demonstration

Run evaluations.py, semantic_evaluation.py and security_evaluation.py against the same BASE_URL and preserve the generated evidence privately. Use SIMULATED_MEAL_HOURS=0 for benchmark parity. Review transcripts and do not publish bearer tokens. For a demo: create a test account, show constrained discovery, compare Pareto options, optimize a group, select a plan, preview checkout, explicitly confirm a simulated order, then show tracking and evaluation evidence. Use actual screen recordings rather than fabricated screenshots.

## Submission limitations

The application is a simulated commerce system, not a real food delivery or payment service. Nutrition and ingredient visuals are illustrative; ETA is estimated. Preference scores are heuristic. Optional meal windows are simulated and disabled for the reported benchmark. Free-tier storage and cold starts can affect availability. Confirm dataset redistribution rights and competition submission requirements before final submission.
