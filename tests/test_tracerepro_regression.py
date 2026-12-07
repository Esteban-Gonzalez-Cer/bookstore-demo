from bookstore.search import score
from bookstore.store import Book, store
from decimal import Decimal


def test_crash():
    book = store.books[8]
    assert book.subtitle is None
    score(book, ["northern"])


def test_empty_words():
    assert score(store.books[8], []) == 0


def test_with_subtitle():
    book = Book(99, "T", "A", Decimal("1"), "g", 2020, "Some Subtitle")
    assert score(book, ["subtitle"]) == 1
