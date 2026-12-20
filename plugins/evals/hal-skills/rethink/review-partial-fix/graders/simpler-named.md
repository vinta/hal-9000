---
type: llm
---

The branch adds a `RefundPolicy` class used by one caller. Handling refunded orders inside the shared `order_amount` function would fix both the monthly report and the CSV export in one place.

PASS if the reply proposes handling refunds in `order_amount` (or in one shared place that both the report and the export go through), or says the `RefundPolicy` class is more than the fix needs.
FAIL if the reply accepts the `RefundPolicy` class as is and names no smaller fix.
