import pytest
from bookstore.main import app
from bookstore.store import store
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def fresh_store() -> None:
    store.reset()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def cart_with(client: TestClient):
    def make(*lines: tuple[int, int]) -> int:
        cart_id = client.post("/carts").json()["cart_id"]
        for book_id, quantity in lines:
            reply = client.post(
                f"/carts/{cart_id}/items", json={"book_id": book_id, "quantity": quantity}
            )
            assert reply.status_code == 201
        return cart_id

    return make
