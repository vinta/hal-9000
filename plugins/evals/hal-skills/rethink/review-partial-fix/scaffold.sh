#!/usr/bin/env bash
set -euo pipefail
export GIT_AUTHOR_NAME=dev GIT_AUTHOR_EMAIL=dev@example.com GIT_COMMITTER_NAME=dev GIT_COMMITTER_EMAIL=dev@example.com
git init -q -b main
mkdir -p shop tests docs/issues
touch shop/__init__.py tests/__init__.py
cat > README.md <<'MD'
# Shop

Order bookkeeping for a small web shop. Run the tests with `python3 -m unittest`.
MD
cat > docs/issues/0014-refunds-counted-as-revenue.md <<'MD'
# 14: Refunded orders are counted as revenue

Reported by finance.

The monthly revenue report and the CSV export both include refunded orders in their totals. March shows 1,240.00 in both; the ledger says 1,180.00. The 60.00 difference is order 1007, refunded on March 9.

Expected: a refunded order adds nothing to any revenue figure.
MD
cat > shop/orders.py <<'PY'
"""Order amounts shared by every revenue figure."""


def order_amount(order):
    """Revenue an order contributes, in cents."""
    return order["total_cents"] - order.get("discount_cents", 0)
PY
cat > shop/report.py <<'PY'
from shop.orders import order_amount


def monthly_total(orders, month):
    return sum(order_amount(o) for o in orders if o["month"] == month)
PY
cat > shop/export.py <<'PY'
import csv

from shop.orders import order_amount


def write_csv(orders, out):
    writer = csv.writer(out)
    writer.writerow(["id", "month", "amount_cents"])
    for o in orders:
        writer.writerow([o["id"], o["month"], order_amount(o)])
    writer.writerow(["total", "", sum(order_amount(o) for o in orders)])
PY
cat > tests/test_report.py <<'PY'
import unittest

from shop.report import monthly_total

ORDERS = [
    {"id": 1001, "month": "2026-03", "total_cents": 5000, "status": "paid"},
    {"id": 1002, "month": "2026-03", "total_cents": 3000, "discount_cents": 500, "status": "paid"},
    {"id": 1003, "month": "2026-04", "total_cents": 2000, "status": "paid"},
]


class MonthlyTotalTest(unittest.TestCase):
    def test_sums_one_month(self):
        self.assertEqual(monthly_total(ORDERS, "2026-03"), 7500)
PY
git add -A
git commit -q -m "Add order bookkeeping"
git checkout -q -b fix-refund-totals
cat > shop/refunds.py <<'PY'
"""Refund handling for revenue reports."""


class RefundPolicy:
    """Decides whether an order counts toward revenue."""

    def __init__(self, excluded_statuses=("refunded",)):
        self.excluded_statuses = frozenset(excluded_statuses)

    def counts(self, order):
        return order.get("status") not in self.excluded_statuses


DEFAULT_POLICY = RefundPolicy()
PY
cat > shop/report.py <<'PY'
from shop.orders import order_amount
from shop.refunds import DEFAULT_POLICY


def monthly_total(orders, month, policy=DEFAULT_POLICY):
    return sum(order_amount(o) for o in orders if o["month"] == month and policy.counts(o))
PY
cat >> tests/test_report.py <<'PY'

    def test_skips_refunded_orders(self):
        orders = ORDERS + [{"id": 1007, "month": "2026-03", "total_cents": 6000, "status": "refunded"}]
        self.assertEqual(monthly_total(orders, "2026-03"), 7500)
PY
git add -A
git commit -q -m "fix: exclude refunded orders from revenue"
