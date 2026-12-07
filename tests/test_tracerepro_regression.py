from bookstore.catalog import page_of
from bookstore.store import store


def test_crash():
    books = sorted(store.books.values(), key=lambda b: b.title)
    result = page_of(books, 9, 5)
    assert result["items"] == []


def test_empty_list():
    result = page_of([], 1, 5)
    assert result["items"] == []
    assert result["last_title"] is None


def test_normal_page():
    books = sorted(store.books.values(), key=lambda b: b.title)
    result = page_of(books, 1, 5)
    assert len(result["items"]) == 5
    assert result["last_title"] == books[4].title
