# bookstore-demo

A small bookstore API (FastAPI, Python 3.12): browse the catalog, search, fill a cart, apply a
discount code, check out and list orders. Data lives in memory and resets on restart.

It is the live demo target for [trace-driven-repro](https://github.com/Esteban-Gonzalez-Cer/trace-driven-repro):
errors are reported with the Sentry SDK to that project's backend, which proposes fixes as
**draft** pull requests made by an AI model. Those pull requests are for human review and are
never merged automatically.

## Run

```bash
docker build --build-arg APP_RELEASE=$(git rev-parse HEAD) -t bookstore-demo .
docker run --rm -p 127.0.0.1:8100:8000 -e SENTRY_DSN=... bookstore-demo
```

Without `SENTRY_DSN`, error reporting is off.

## Test

```bash
pip install --no-deps -r requirements.lock && pip install --no-deps -e .
python -m pytest
```

## API

| Method | Path | |
|---|---|---|
| GET | `/books?page=&size=&genre=` | one page of the catalog |
| GET | `/books/{id}` | one book |
| GET | `/search?q=` | search titles and authors |
| POST | `/carts` | new cart |
| POST | `/carts/{id}/items` | add a book (`book_id`, `quantity`) |
| DELETE | `/carts/{id}/items/{book_id}` | remove a book |
| POST | `/carts/{id}/discount` | apply a discount code (`code`) |
| GET | `/carts/{id}` | cart summary |
| POST | `/checkout/{cart_id}` | place the order |
| GET | `/orders?since=` | orders, optionally since a date |
| GET | `/orders/{id}` | one order |
| GET | `/health` | liveness and release |

MIT license.
