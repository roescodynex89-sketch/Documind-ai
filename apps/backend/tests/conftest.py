"""Pytest fixtures.

DB-dependent tests use TEST_DATABASE_URL (real Postgres+pgvector).
If absent, they skip — per spec SQLite is banned.
"""
from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://x:x@localhost/x")
os.environ.setdefault("GEMINI_API_KEY", "test-key-not-used")
os.environ.setdefault("SESSION_SECRET", "x" * 64)
os.environ.setdefault("APP_ENV", "test")

from app.main import create_app  # noqa: E402


@pytest.fixture(scope="session")
def client() -> TestClient:
    return TestClient(create_app())


@pytest.fixture(scope="session")
def db_url() -> str:
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL not set — DB-dependent tests skipped.")
    return url


@pytest.fixture()
def anon_client():
    """Fresh client with its own cookie jar (isolated session)."""
    with TestClient(create_app()) as c:
        yield c


def init_session(client: TestClient) -> tuple[str, str]:
    """Helper: boot a session. Returns (session_id, csrf_token)."""
    resp = client.post("/api/v1/session/init")
    assert resp.status_code == 200, resp.text
    body = resp.json()
    csrf = client.cookies.get("documind_csrf")
    assert csrf, "CSRF cookie not set"
    return body["session_id"], csrf