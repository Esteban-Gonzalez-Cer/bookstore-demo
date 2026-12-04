"""Error reporting with the Sentry SDK. Off unless SENTRY_DSN is set."""

from __future__ import annotations

import os
import re
from typing import Any

import sentry_sdk

DROPPED_REQUEST_KEYS = ("headers", "cookies", "env", "data")
FRAME_EXTRAS = ("vars", "pre_context", "context_line", "post_context")
# Where hosts put the deployed commit: our own build argument first, then Render, Railway and
# a generic name.
COMMIT_VARIABLES = ("APP_RELEASE", "RENDER_GIT_COMMIT", "RAILWAY_GIT_COMMIT_SHA", "GIT_COMMIT_SHA")
_SHA = re.compile(r"[0-9a-f]{40}")


def release() -> str:
    """The deployed commit: the first full commit SHA in `COMMIT_VARIABLES`, else
    `APP_RELEASE` as given, else "dev"."""
    for name in COMMIT_VARIABLES:
        value = os.environ.get(name, "").strip().lower()
        if _SHA.fullmatch(value):
            return value
    return os.environ.get("APP_RELEASE", "").strip() or "dev"


def _frames(event: dict[str, Any]) -> list[dict[str, Any]]:
    values = (event.get("exception") or {}).get("values") or []
    threads = (event.get("threads") or {}).get("values") or []
    return [
        frame
        for value in [*values, *threads]
        for frame in ((value.get("stacktrace") or {}).get("frames") or [])
        if isinstance(frame, dict)
    ]


def scrub(event: dict[str, Any], hint: dict[str, Any]) -> dict[str, Any]:
    """Send only what a fix needs.

    The request keeps its method, URL, query string and JSON body; headers, cookies and the
    server environment are dropped. Only the app's own frames keep their local variables and
    source lines: a framework frame's variables hold the raw request, headers included.
    """
    request = event.get("request")
    if isinstance(request, dict):
        body = request.get("data")
        for key in DROPPED_REQUEST_KEYS:
            request.pop(key, None)
        if isinstance(body, (dict, list)):
            request["data"] = body
    for frame in _frames(event):
        if frame.get("in_app") is not True:
            for key in FRAME_EXTRAS:
                frame.pop(key, None)
    for key in ("breadcrumbs", "extra", "user"):
        event.pop(key, None)
    return event


def init_sentry() -> bool:
    dsn = os.environ.get("SENTRY_DSN", "").strip()
    if not dsn:
        return False
    sentry_sdk.init(
        dsn=dsn,
        release=release(),
        environment=os.environ.get("APP_ENV", "demo"),
        server_name="bookstore",
        in_app_include=["bookstore"],
        traces_sample_rate=0.0,
        data_collection={
            "user_info": False,
            "cookies": {"mode": "off"},
            "http_headers": {"request": {"mode": "off"}},
            "http_bodies": ["incoming_request"],
            "stack_frame_variables": True,
            "frame_context_lines": 5,
        },
        before_send=scrub,
    )
    return True
