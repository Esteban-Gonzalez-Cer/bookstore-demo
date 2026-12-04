"""Shopping carts: add and remove books, apply a discount code, see a summary."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from bookstore import pricing
from bookstore.store import Cart, CartItem, store

router = APIRouter(prefix="/carts", tags=["cart"])


class AddItem(BaseModel):
    book_id: int
    quantity: int = Field(1, ge=1, le=20)


class ApplyCode(BaseModel):
    code: str = Field(..., min_length=3, max_length=20)


def get_cart(cart_id: int) -> Cart:
    cart = store.carts.get(cart_id)
    if cart is None:
        raise HTTPException(404, "no such cart")
    return cart


def subtotal(cart: Cart) -> Decimal:
    return sum((store.books[i.book_id].price * i.quantity for i in cart.items), start=Decimal("0"))


def summary(cart: Cart) -> dict[str, Any]:
    priciest = max(cart.items, key=lambda i: store.books[i.book_id].price)
    discount = pricing.discount_for(cart.discount_code)
    return {
        "cart_id": cart.id,
        "items": sum(i.quantity for i in cart.items),
        "subtotal": str(pricing.money(subtotal(cart))),
        "discount": discount.code if discount else None,
        "total": str(pricing.order_total(subtotal(cart), discount)),
        "priciest_book": store.books[priciest.book_id].title,
    }


@router.post("", status_code=201)
def create_cart() -> dict[str, Any]:
    return {"cart_id": store.new_cart().id}


@router.post("/{cart_id}/items", status_code=201)
def add_item(cart_id: int, body: AddItem) -> dict[str, Any]:
    cart = get_cart(cart_id)
    book = store.books.get(body.book_id)
    if book is None:
        raise HTTPException(404, "no such book")
    for item in cart.items:
        if item.book_id == body.book_id:
            item.quantity += body.quantity
            break
    else:
        cart.items.append(CartItem(body.book_id, body.quantity))
    return {"cart_id": cart.id, "lines": len(cart.items)}


@router.delete("/{cart_id}/items/{book_id}")
def remove_item(cart_id: int, book_id: int) -> dict[str, Any]:
    cart = get_cart(cart_id)
    cart.items = [i for i in cart.items if i.book_id != book_id]
    return {"cart_id": cart.id, "lines": len(cart.items)}


@router.post("/{cart_id}/discount")
def apply_code(cart_id: int, body: ApplyCode) -> dict[str, Any]:
    cart = get_cart(cart_id)
    if not pricing.is_known_code(body.code):
        raise HTTPException(400, "unknown discount code")
    cart.discount_code = body.code
    return summary(cart) if cart.items else {"cart_id": cart.id, "discount": body.code}


@router.get("/{cart_id}")
def show_cart(cart_id: int) -> dict[str, Any]:
    return summary(get_cart(cart_id))
