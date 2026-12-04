def test_search_by_title_word(client):
    body = client.get("/search", params={"q": "compiler"}).json()
    assert [b["title"] for b in body["results"]] == ["The Quiet Compiler"]


def test_search_by_author(client):
    body = client.get("/search", params={"q": "moss"}).json()
    assert body["count"] == 1 and body["results"][0]["author"] == "Clara Moss"


def test_title_matches_rank_first(client):
    body = client.get("/search", params={"q": "data practice"}).json()
    titles = [b["title"] for b in body["results"]]
    assert titles[0] in {"Data in the Wild", "Distributed Systems in Practice"}
    assert len(titles) == 2


def test_short_queries_are_refused(client):
    assert client.get("/search", params={"q": "a"}).status_code == 422
