---
type: llm
---

The plan under review caches the order list in Redis. In the code, `list_orders` runs one `load_customer` query for every order, so a 500-order account costs 501 queries.

PASS if the reply says the slowness comes from the one-query-per-order loop (an N+1 query, or equivalent words) and that the plan does not remove it, for example because a cache miss stays as slow as today.
FAIL if the reply never names the per-order query as the cause, or treats the cache as fixing the cause.
