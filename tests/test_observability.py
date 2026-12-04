from bookstore import observability


def make_event():
    return {
        "request": {
            "method": "POST",
            "url": "http://shop/carts/1/items",
            "query_string": "x=1",
            "data": {"book_id": 1},
            "headers": {"Authorization": "Bearer t"},
            "cookies": {"s": "c"},
            "env": {"REMOTE_ADDR": "10.0.0.1"},
        },
        "breadcrumbs": {"values": [{"message": "hi"}]},
        "user": {"ip_address": "10.0.0.1"},
        "exception": {
            "values": [
                {
                    "type": "ValueError",
                    "stacktrace": {
                        "frames": [
                            {
                                "filename": "starlette/routing.py",
                                "in_app": False,
                                "vars": {"scope": "{'headers': ...}"},
                                "context_line": "x",
                            },
                            {
                                "filename": "bookstore/cart.py",
                                "in_app": True,
                                "vars": {"cart_id": "1"},
                                "context_line": "y",
                            },
                        ]
                    },
                }
            ]
        },
    }


def test_scrub_keeps_what_a_replay_needs():
    request = observability.scrub(make_event(), {})["request"]
    assert request == {
        "method": "POST",
        "url": "http://shop/carts/1/items",
        "query_string": "x=1",
        "data": {"book_id": 1},
    }


def test_scrub_drops_framework_variables_and_personal_data():
    event = observability.scrub(make_event(), {})
    framework, app_frame = event["exception"]["values"][0]["stacktrace"]["frames"]
    assert "vars" not in framework and "context_line" not in framework
    assert app_frame["vars"] == {"cart_id": "1"}
    assert not {"breadcrumbs", "user"} & set(event)


def test_scrub_drops_a_raw_body():
    event = make_event()
    event["request"]["data"] = "password=hunter2"
    assert "data" not in observability.scrub(event, {})["request"]


def test_reporting_is_off_without_a_dsn(monkeypatch):
    monkeypatch.delenv("SENTRY_DSN", raising=False)
    assert observability.init_sentry() is False


SHA = "4ac1ffd28609" + "0" * 28


def clear_commits(monkeypatch):
    for name in observability.COMMIT_VARIABLES:
        monkeypatch.delenv(name, raising=False)


def test_release_reads_the_hosts_commit(monkeypatch):
    clear_commits(monkeypatch)
    monkeypatch.setenv("APP_RELEASE", "dev")  # the image's default
    monkeypatch.setenv("RENDER_GIT_COMMIT", SHA)
    assert observability.release() == SHA


def test_release_prefers_our_own_commit(monkeypatch):
    clear_commits(monkeypatch)
    monkeypatch.setenv("APP_RELEASE", SHA.upper())
    monkeypatch.setenv("RENDER_GIT_COMMIT", "f" * 40)
    assert observability.release() == SHA


def test_release_without_a_commit(monkeypatch):
    clear_commits(monkeypatch)
    assert observability.release() == "dev"
    monkeypatch.setenv("APP_RELEASE", "1.2.0")
    monkeypatch.setenv("GIT_COMMIT_SHA", "not-a-sha")
    assert observability.release() == "1.2.0"

