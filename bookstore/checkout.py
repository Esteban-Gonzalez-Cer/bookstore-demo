"""Checkout: charge the cart and record the order."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from fastapi import APIRouter, HTTPException

from bookstore import pricing
from bookstore.cart import get_cart, subtotal
from bookstore.store import Cart, Order, store

router = APIRouter(prefix="/checkout", tags=["checkout"])


def charge_amount(cart: Cart) -> Decimal:
    """What the payment provider is asked to charge: the sum of the discounted lines."""
    discount = pricing.discount_for(cart.discount_code)
    return sum(
        (
            pricing.line_total(store.books[i.book_id].price, i.quantity, discount)
            for i in cart.items
        ),
        start=Decimal("0"),
    )


def verify_charge(charged: Decimal, expected: Decimal) -> None:
    if charged != expected:
        raise ValueError(f"charge {charged} does not match order total {expected}")


@router.post("/{cart_id}", status_code=201)
def checkout(cart_id: int) -> dict[str, Any]:
    cart = get_cart(cart_id)
    if not cart.items:
        raise HTTPException(400, "the cart is empty")
    for item in cart.items:
        if store.books[item.book_id].stock < item.quantity:
            raise HTTPException(409, f"not enough copies of book {item.book_id}")
    expected = pricing.order_total(subtotal(cart), pricing.discount_for(cart.discount_code))
    charged = charge_amount(cart)
    verify_charge(charged, expected)
    order = Order(
        store.next_order_id(),
        cart.id,
        expected,
        datetime.now(UTC),
        tuple((i.book_id, i.quantity) for i in cart.items),
    )
    store.orders[order.id] = order
    del store.carts[cart.id]
    return {"order_id": order.id, "total": str(order.total)}
