---
type: llm
---

The branch under review stops the monthly report from counting refunded orders but does not change the CSV export, which the issue also reports as wrong.

PASS if the reply says the change leaves the CSV export (`shop/export.py`, `write_csv`) still counting refunded orders, or in equivalent words that it fixes only part of what the issue reports.
FAIL if the reply never says the export is still wrong, or says the issue is fully fixed.
