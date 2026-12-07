"""Browsing the catalog, one page at a time."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException, Query

from bookstore.store import Book, store

router = APIRouter(prefix="/books", tags=["catalog"])


def book_view(book: Book) -> dict[str, Any]:
    return {
        "id": book.id,
        "title": book.title,
        "subtitle": book.subtitle,
        "author": book.author,
        "price": str(book.price),
        "genre": book.genre,
        "year": book.year,
        "in_stock": book.stock > 0,
    }


def page_of(books: list[Book], page: int, size: int) -> dict[str, Any]:
    """One page of `books` (pages start at 1), with the title the next page starts after."""
    start = (page - 1) * size
    items = books[start : start + size]
    return {
        "page": page,
        "size": size,
        "total": len(books),
        "items": [book_view(b) for b in items],
        "last_title": items[-1].title if items else None,
    }


@router.get("")
def list_books(
    page: int = Query(1, ge=1),
    size: int = Query(5, ge=1, le=50),
    genre: str | None = None,
) -> dict[str, Any]:
    books = sorted(store.books.values(), key=lambda b: b.title)
    if genre:
        books = [b for b in books if b.genre == genre.lower()]
    return page_of(books, page, size)


@router.get("/{book_id}")
def get_book(book_id: int) -> dict[str, Any]:
    book = store.books.get(book_id)
    if book is None:
        raise HTTPException(404, "no such book")
    return book_view(book)
