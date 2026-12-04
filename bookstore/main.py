"""The bookstore API.

uvicorn bookstore.main:app --port 8000
"""

from __future__ import annotations

import os
from typing import Any

from fastapi import FastAPI

from bookstore.observability import init_sentry

# Error reporting starts before the routes are defined: the SDK wraps each route as it is made,
# and only a wrapped route reports the request's JSON body with a crash.
init_sentry()

from bookstore import cart, catalog, checkout, orders, search  # noqa: E402


def create_app() -> FastAPI:
    app = FastAPI(title="Bookstore", version="0.1.0")
    for module in (catalog, search, cart, checkout, orders):
        app.include_router(module.router)

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {"ok": True, "release": os.environ.get("APP_RELEASE", "dev")}

    return app


app = create_app()
