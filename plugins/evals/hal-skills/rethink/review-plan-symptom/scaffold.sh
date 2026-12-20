#!/usr/bin/env bash
set -euo pipefail
mkdir -p shop docs/issues docs/plans
touch shop/__init__.py
cat > README.md <<'MD'
# Shop

Order API for a small web shop: Flask, SQLite, one process. Run the tests with `python3 -m unittest`.
MD
cat > docs/issues/0021-slow-order-list.md <<'MD'
# 21: The order list is slow for large accounts

Reported by support.

`GET /orders` takes about 4 seconds for an account with 500 orders. An account with 20 orders gets its list in about 150 ms. The response is the same 500 rows every time until the customer places a new order.

Expected: the list loads in under 500 ms for any account.
MD
cat > shop/db.py <<'PY'
import sqlite3

conn = sqlite3.connect("shop.db")
conn.row_factory = sqlite3.Row


def query(sql, params=()):
    return conn.execute(sql, params).fetchall()
PY
cat > shop/api.py <<'PY'
from flask import Flask, jsonify, request

from shop.db import query

app = Flask(__name__)


def load_customer(customer_id):
    return query("SELECT id, name, email FROM customers WHERE id = ?", (customer_id,))[0]


@app.get("/orders")
def list_orders():
    account_id = request.args["account_id"]
    orders = query("SELECT id, customer_id, total_cents FROM orders WHERE account_id = ?", (account_id,))
    rows = []
    for order in orders:
        customer = load_customer(order["customer_id"])
        rows.append({"id": order["id"], "total_cents": order["total_cents"], "customer": customer["name"]})
    return jsonify(rows)
PY
cat > docs/plans/0021-cache-order-list.md <<'MD'
# Plan: cache the order list

For issue 21 (`docs/issues/0021-slow-order-list.md`).

## Goal

`GET /orders` answers in under 500 ms for any account.

## Approach

The response for an account rarely changes, so cache it.

1. Add Redis to the deployment and `redis-py` to the dependencies.
2. In `list_orders`, look up `orders:<account_id>` in Redis and return it on a hit.
3. On a miss, build the response as today and store it for 60 seconds.
4. Delete `orders:<account_id>` whenever an order for that account is created, updated or refunded.
5. Add a `CACHE_ENABLED` setting so the cache can be switched off.

## Testing

Unit tests for hit, miss and invalidation with a fake Redis client.
MD
