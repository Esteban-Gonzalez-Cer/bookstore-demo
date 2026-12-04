"""Order history."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, HTTPException

from bookstore.store import Order, store

router = APIRouter(prefix="/orders", tags=["orders"])

DATE_FORMAT = "%Y-%m-%d"


def order_view(order: Order) -> dict[str, Any]:
    return {
        "order_id": order.id,
        "total": str(order.total),
        "placed_at": order.placed_at.isoformat(),
        "books": [{"book_id": b, "quantity": q} for b, q in order.lines],
    }


def parse_since(value: str) -> datetime:
    return datetime.strptime(value, DATE_FORMAT).replace(tzinfo=UTC)


@router.get("")
def list_orders(since: str | None = None) -> dict[str, Any]:
    orders = sorted(store.orders.values(), key=lambda o: o.placed_at)
    if since:
        start = parse_since(since)
        orders = [o for o in orders if o.placed_at >= start]
    return {"count": len(orders), "orders": [order_view(o) for o in orders]}


@router.get("/{order_id}")
def get_order(order_id: int) -> dict[str, Any]:
    order = store.orders.get(order_id)
    if order is None:
        raise HTTPException(404, "no such order")
    return order_view(order)
