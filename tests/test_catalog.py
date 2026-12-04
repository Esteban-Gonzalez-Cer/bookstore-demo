def test_health(client):
    assert client.get("/health").json()["ok"] is True


def test_first_page_is_sorted_by_title(client):
    body = client.get("/books", params={"size": 5}).json()
    titles = [b["title"] for b in body["items"]]
    assert body["total"] == 12 and len(titles) == 5
    assert titles == sorted(titles)
    assert body["last_title"] == titles[-1]


def test_second_page_continues_the_first(client):
    first = client.get("/books", params={"size": 5}).json()["items"]
    second = client.get("/books", params={"page": 2, "size": 5}).json()["items"]
    assert first[-1]["title"] < second[0]["title"]


def test_filter_by_genre(client):
    body = client.get("/books", params={"genre": "Fiction"}).json()
    assert body["total"] == 3
    assert {b["genre"] for b in body["items"]} == {"fiction"}


def test_get_one_book(client):
    book = client.get("/books/1").json()
    assert book["title"] == "The Quiet Compiler" and book["price"] == "12.99"


def test_unknown_book_is_404(client):
    assert client.get("/books/999").status_code == 404


def test_page_size_is_limited(client):
    assert client.get("/books", params={"size": 500}).status_code == 422
