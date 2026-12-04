def test_add_books_and_see_the_total(client, cart_with):
    cart_id = cart_with((1, 2), (2, 1))
    body = client.get(f"/carts/{cart_id}").json()
    assert body["items"] == 3 and body["subtotal"] == "34.43" and body["total"] == "34.43"
    assert body["priciest_book"] == "The Quiet Compiler"


def test_adding_the_same_book_twice_adds_up(client, cart_with):
    cart_id = cart_with((3, 1), (3, 2))
    assert client.get(f"/carts/{cart_id}").json()["items"] == 3


def test_remove_one_of_two_lines(client, cart_with):
    cart_id = cart_with((1, 1), (5, 1))
    assert client.delete(f"/carts/{cart_id}/items/1").json()["lines"] == 1
    assert client.get(f"/carts/{cart_id}").json()["priciest_book"] == "Counting Stars"


def test_unknown_cart_and_book(client, cart_with):
    assert client.get("/carts/999").status_code == 404
    cart_id = cart_with()
    reply = client.post(f"/carts/{cart_id}/items", json={"book_id": 999, "quantity": 1})
    assert reply.status_code == 404


def test_quantity_is_validated(client, cart_with):
    cart_id = cart_with()
    reply = client.post(f"/carts/{cart_id}/items", json={"book_id": 1, "quantity": 0})
    assert reply.status_code == 422


def test_a_discount_code_lowers_the_total(client, cart_with):
    cart_id = cart_with((1, 1))
    body = client.post(f"/carts/{cart_id}/discount", json={"code": "WELCOME10"}).json()
    assert body["discount"] == "WELCOME10" and body["total"] == "11.69"


def test_unknown_codes_are_refused(client, cart_with):
    cart_id = cart_with((1, 1))
    reply = client.post(f"/carts/{cart_id}/discount", json={"code": "FREEBOOKS"})
    assert reply.status_code == 400
