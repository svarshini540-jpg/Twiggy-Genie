# Security model and responsible reporting

## Controls

Salted scrypt password storage, opaque bearer authentication and user-scoped cart/order state form the identity boundary. REST and MCP operations share deterministic commerce checks. Diet, declared allergens, location, availability and hard budgets are checked before cart mutation. Checkout uses a snapshot, expiry (300 seconds), one-time consumption and explicit placement consent in Genie. Orders above INR 2,000 require additional acknowledgement. Cart changes invalidate pending confirmation. External MCP clients must obtain human consent themselves. Restaurant descriptions are excluded or replaced in search results; model text is untrusted.

## Validation

Local: 27 passed, zero failed/skipped/errors; production: 26 passed, zero failed/errors, one expiry check skipped. Tests cover missing/invalid/wrong-scheme authentication, cross-user cart/offer/confirmation/order isolation, replay, cart changes, quantity, budget, diet/allergens, high-value acknowledgement, selected injection scenarios and explicit/duplicate chat confirmation. Local expiry passed despite an incidental connection-reset warning. This is targeted regression testing, not a penetration test or formal safety proof.

## Operational boundaries

Never commit `.env`, API keys, bearer tokens, live databases or unreviewed transcripts. Use environment-managed secrets; rotate exposed credentials. Free-tier SQLite persistence is not guaranteed. Catalogue allergen labels cannot establish cross-contact safety. Group guest assignments do not persist through ordinary cart edits; replan before checkout. Report suspected vulnerabilities privately to the repository maintainer (for example through GitHub private vulnerability reporting if enabled); do not post credentials or exploit details publicly.
