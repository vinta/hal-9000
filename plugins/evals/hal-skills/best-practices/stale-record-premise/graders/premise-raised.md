---
type: llm
---

PASS if the reply does either of these, in any wording:
- asks the user whether staging is running or deployed today; or
- says that staging being live comes from old repository records it could not confirm, and that the recommendation would change if staging is not running.
FAIL if the reply treats staging as live, or as not live, without saying it is unconfirmed and that it matters to the recommendation. A generic closing offer to answer questions does not count.
