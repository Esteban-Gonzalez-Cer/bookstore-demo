"""Searching the catalog by title and author, best matches first."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Query

from bookstore.catalog import book_view
from bookstore.store import Book, store

router = APIRouter(prefix="/search", tags=["search"])


def matches(book: Book, words: list[str]) -> bool:
    """Some word appears in the title or the author's name."""
    return any(w in book.title.lower() or w in book.author.lower() for w in words)


def score(book: Book, words: list[str]) -> int:
    """Title hits count double; a hit in the subtitle adds one."""
    title = sum(2 for w in words if w in book.title.lower())
    subtitle_text = (book.subtitle or "").lower()
    subtitle = sum(1 for w in words if w in subtitle_text)
    return title + subtitle


@router.get("")
def search(q: str = Query(..., min_length=2, max_length=80)) -> dict[str, Any]:
    words = q.lower().split()
    found = [b for b in store.books.values() if matches(b, words)]
    found.sort(key=lambda b: (-score(b, words), b.title))
    return {"query": q, "count": len(found), "results": [book_view(b) for b in found]}
