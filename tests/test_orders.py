def test_list_orders_since_a_date(client, cart_with):
    client.post(f"/checkout/{cart_with((1, 1))}")
    client.post(f"/checkout/{cart_with((2, 1))}")
    assert client.get("/orders").json()["count"] == 2
    assert client.get("/orders", params={"since": "2020-01-01"}).json()["count"] == 2
    assert client.get("/orders", params={"since": "2999-01-01"}).json()["count"] == 0


def test_unknown_order_is_404(client):
    assert client.get("/orders/42").status_code == 404
