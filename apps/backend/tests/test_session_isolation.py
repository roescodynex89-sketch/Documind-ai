"""Session + CSRF behavior tests."""
from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import init_session


# ---------------------------------------------------------------------------
# Session cookie
# ---------------------------------------------------------------------------
def test_session_init_creates_cookie(anon_client: TestClient):
    resp = anon_client.post("/api/v1/session/init")
    assert resp.status_code == 200
    body = resp.json()
    assert body["created"] is True
    assert body["session_id"]
    # Both cookies must be set
    assert anon_client.cookies.get("documind_session")
    assert anon_client.cookies.get("documind_csrf")


def test_session_init_is_idempotent(anon_client: TestClient):
    first = anon_client.post("/api/v1/session/init").json()
    second = anon_client.post("/api/v1/session/init").json()
    assert second["created"] is False
    assert second["session_id"] == first["session_id"]


def test_tampered_cookie_rejected(anon_client: TestClient):
    # Send a bogus cookie directly — signature must fail -> new session issued
    anon_client.cookies.set("documind_session", "garbage.signed.value")
    resp = anon_client.post("/api/v1/session/init")
    assert resp.status_code == 200
    body = resp.json()
    assert body["created"] is True  # invalid cookie discarded


# ---------------------------------------------------------------------------
# Isolation between clients
# ---------------------------------------------------------------------------
def test_two_clients_get_distinct_sessions():
    with TestClient(create_app()) as a, TestClient(create_app()) as b:
        sid_a, _ = init_session(a)
        sid_b, _ = init_session(b)
        assert sid_a != sid_b


def test_session_cookie_is_httponly():
    with TestClient(create_app()) as c:
        resp = c.post("/api/v1/session/init")
        raw = resp.headers.get_list("set-cookie")
        session_cookie = next(h for h in raw if "documind_session=" in h)
        csrf_cookie = next(h for h in raw if "documind_csrf=" in h)
        assert "httponly" in session_cookie.lower()
        assert "httponly" not in csrf_cookie.lower()  # JS must read CSRF


# ---------------------------------------------------------------------------
# CSRF verification primitive
# ---------------------------------------------------------------------------
def test_verify_csrf_rejects_mismatch():
    from app.core.errors import CSRFError
    from app.core.security import verify_csrf

    try:
        verify_csrf("abc", "xyz")
    except CSRFError as exc:
        assert exc.code == "CSRF_FAILED"
    else:
        raise AssertionError("Mismatched CSRF tokens must raise CSRFError")


def test_verify_csrf_rejects_missing():
    from app.core.errors import CSRFError
    from app.core.security import verify_csrf

    for cookie, header in [(None, "x"), ("x", None), (None, None)]:
        try:
            verify_csrf(cookie, header)
        except CSRFError:
            pass
        else:
            raise AssertionError(f"CSRF must fail for ({cookie!r}, {header!r})")