"""Money: line totals, discount codes and the order total."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


@dataclass(frozen=True)
class Discount:
    code: str
    percent: int
    minimum: Decimal = Decimal("0")


DISCOUNTS = {
    "WELCOME10": Discount("WELCOME10", 10),
    "BOOKWORM15": Discount("BOOKWORM15", 15, Decimal("20.00")),
    "HOLIDAY20": Discount("HOLIDAY20", 20, Decimal("40.00")),
}


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def is_known_code(code: str) -> bool:
    return code.strip().upper() in DISCOUNTS


def discount_for(code: str | None) -> Discount | None:
    if not code:
        return None
    return DISCOUNTS[code]


def rate(discount: Discount | None) -> Decimal:
    return Decimal(100 - discount.percent) / 100 if discount else Decimal(1)


def line_total(price: Decimal, quantity: int, discount: Discount | None) -> Decimal:
    return money(price * quantity * rate(discount))


def order_total(subtotal: Decimal, discount: Discount | None) -> Decimal:
    return money(subtotal * rate(discount))
