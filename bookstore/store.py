"""In-memory data for the bookstore. Reset with `reset()`; the app starts with the seed data."""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal


@dataclass(frozen=True)
class Book:
    id: int
    title: str
    author: str
    price: Decimal
    genre: str
    year: int
    subtitle: str | None = None
    stock: int = 10


@dataclass
class CartItem:
    book_id: int
    quantity: int


@dataclass
class Cart:
    id: int
    items: list[CartItem] = field(default_factory=list)
    discount_code: str | None = None


@dataclass(frozen=True)
class Order:
    id: int
    cart_id: int
    total: Decimal
    placed_at: datetime
    lines: tuple[tuple[int, int], ...]


SEED_BOOKS = [
    Book(
        1,
        "The Quiet Compiler",
        "Ada Lin",
        Decimal("12.99"),
        "technology",
        2021,
        "Notes on Building Language Tools",
    ),
    Book(2, "Rivers of Salt", "Maya Torres", Decimal("8.45"), "fiction", 2019, "A Novel"),
    Book(
        3,
        "Practical Gardens",
        "Oren Hale",
        Decimal("24.50"),
        "home",
        2022,
        "A Year of Small Harvests",
    ),
    Book(4, "The Glass Orchard", "Ines Varga", Decimal("15.75"), "fiction", 2020, "A Novel"),
    Book(
        5,
        "Counting Stars",
        "Tomas Reyes",
        Decimal("9.99"),
        "science",
        2018,
        "An Amateur's Guide to the Night Sky",
    ),
    Book(
        6,
        "Distributed Systems in Practice",
        "Kenji Mori",
        Decimal("31.20"),
        "technology",
        2023,
        "Lessons from Production",
    ),
    Book(
        7, "Small Kitchens", "Lea Novak", Decimal("6.35"), "home", 2017, "Recipes for Tiny Spaces"
    ),
    Book(8, "Northern Lights", "Sara Berg", Decimal("18.40"), "travel", 2024),
    Book(
        9,
        "Patterns of Clay",
        "Amir Haddad",
        Decimal("21.00"),
        "art",
        2016,
        "Ceramics for Beginners",
    ),
    Book(
        10,
        "The Last Lighthouse",
        "Clara Moss",
        Decimal("11.25"),
        "fiction",
        2025,
        "Stories from the Coast",
    ),
    Book(
        11,
        "Data in the Wild",
        "Priya Raman",
        Decimal("27.80"),
        "technology",
        2022,
        "Field Notes on Messy Datasets",
    ),
    Book(
        12, "Mountain Roads", "Luca Bianchi", Decimal("14.60"), "travel", 2021, "Driving the Alps"
    ),
]


class Store:
    def __init__(self) -> None:
        self.books: dict[int, Book] = {}
        self.carts: dict[int, Cart] = {}
        self.orders: dict[int, Order] = {}
        self._cart_ids = itertools.count(1)
        self._order_ids = itertools.count(1)

    def reset(self) -> None:
        self.books = {book.id: book for book in SEED_BOOKS}
        self.carts = {}
        self.orders = {}
        self._cart_ids = itertools.count(1)
        self._order_ids = itertools.count(1)

    def new_cart(self) -> Cart:
        cart = Cart(next(self._cart_ids))
        self.carts[cart.id] = cart
        return cart

    def next_order_id(self) -> int:
        return next(self._order_ids)


store = Store()
store.reset()
