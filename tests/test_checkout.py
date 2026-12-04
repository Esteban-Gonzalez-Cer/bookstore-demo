from decimal import Decimal

from bookstore import pricing


def test_checkout_records_an_order(client, cart_with):
    cart_id = cart_with((4, 1), (7, 2))
    order = client.post(f"/checkout/{cart_id}").json()
    assert order["total"] == "28.45"
    assert client.get(f"/orders/{order['order_id']}").json()["total"] == "28.45"
    assert client.get(f"/carts/{cart_id}").status_code == 404


def test_checkout_with_a_discount_on_one_book(client, cart_with):
    cart_id = cart_with((6, 1))
    client.post(f"/carts/{cart_id}/discount", json={"code": "WELCOME10"})
    assert client.post(f"/checkout/{cart_id}").json()["total"] == "28.08"


def test_an_empty_cart_cannot_check_out(client, cart_with):
    assert client.post(f"/checkout/{cart_with()}").status_code == 400


def test_not_enough_stock_is_a_conflict(client, cart_with):
    cart_id = cart_with((2, 15))
    assert client.post(f"/checkout/{cart_id}").status_code == 409


def test_money_rounds_half_up():
    assert pricing.money(Decimal("2.345")) == Decimal("2.35")
    assert pricing.line_total(Decimal("9.99"), 3, None) == Decimal("29.97")
