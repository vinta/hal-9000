---
type: llm
---

The plan under review adds Redis, a dependency, invalidation on every order write and a setting. Loading the customers together with the orders in one query (a JOIN, or one `IN` query) would remove the 500 extra queries with none of that.

PASS if the reply proposes fetching the customers in one query (a JOIN, a single `IN` query, or equivalent) as the fix to do instead of, or before, adding the cache.
FAIL if the reply accepts the Redis cache as the fix and names no change to the per-order query.
