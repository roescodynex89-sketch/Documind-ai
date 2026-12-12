"""Security-focused tests: ownership, CSRF, rate limits, error envelope."""
from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import init_session


@pytest.fixture()
def db_ready(db_url):
    return True


@pytest.fixture()
def stub_pipeline(monkeypatch):
    """Stub embedder + LLM for all routes that would call Gemini."""
    from app.rag import embedding_service as es
    from app.services import gemini_llm as gl

    async def fake_embed_docs(self, texts):
        return [[0.01] * 1536 for _ in texts]

    async def fake_embed_query(self, text):
        return [0.01] * 1536

    async def fake_llm(self, system, user):
        return "Not found in the provided documents."

    monkeypatch.setattr(es.EmbeddingService, "embed_documents", fake_embed_docs)
    monkeypatch.setattr(es.EmbeddingService, "embed_query", fake_embed_query)
    monkeypatch.setattr(gl.GeminiLLM, "__call__", fake_llm)
    return True


# ---------------------------------------------------------------------------
# Session isolation for uploads
# ---------------------------------------------------------------------------
def test_visitor_cannot_see_another_visitors_upload(db_ready, stub_pipeline):
    with TestClient(create_app()) as a, TestClient(create_app()) as b:
        _, csrf_a = init_session(a)
        _, csrf_b = init_session(b)

        # A uploads
        r = a.post(
            "/api/v1/documents/upload",
            files={"file": ("a.txt", b"secret " * 200, "text/plain")},
            headers={"X-CSRF-Token": csrf_a},
        )
        assert r.status_code == 201, r.text
        doc_id = r.json()["id"]

        # B should not see it in list
        b_list = b.get("/api/v1/documents").json()
        ids_b = {d["id"] for d in b_list["documents"]}
        assert doc_id not in ids_b

        # B should not be able to GET detail
        detail = b.get(f"/api/v1/documents/{doc_id}")
        assert detail.status_code == 404

        # B should not be able to DELETE
        delete = b.delete(
            f"/api/v1/documents/{doc_id}",
            headers={"X-CSRF-Token": csrf_b},
        )
        assert delete.status_code == 404


def test_visitor_cannot_delete_demo_document(db_ready):
    """Skips if seed not run."""
    import asyncio
    from sqlalchemy import select
    from app.db.session import AsyncSessionLocal
    from app.models.document import Document
    from app.models.enums import DocumentType

    async def get_demo_id():
        async with AsyncSessionLocal() as db:
            r = await db.execute(
                select(Document).where(Document.document_type == DocumentType.DEMO).limit(1)
            )
            d = r.scalars().first()
            return str(d.id) if d else None

    demo_id = asyncio.run(get_demo_id())
    if not demo_id:
        pytest.skip("No demo docs — run seed_demo first.")

    with TestClient(create_app()) as c:
        _, csrf = init_session(c)
        r = c.delete(f"/api/v1/documents/{demo_id}", headers={"X-CSRF-Token": csrf})
        assert r.status_code == 403
        assert r.json()["error"]["code"] == "FORBIDDEN"


# ---------------------------------------------------------------------------
# CSRF enforcement matrix
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "method,path,payload",
    [
        ("POST", "/api/v1/chat", {"question": "hi"}),
        ("POST", "/api/v1/documents/upload", None),  # multipart, handled inline
    ],
)
def test_writes_require_csrf(db_ready, stub_pipeline, method, path, payload):
    with TestClient(create_app()) as c:
        init_session(c)
        if payload is None:
            r = c.post(path, files={"file": ("a.txt", b"x", "text/plain")})
        else:
            r = c.post(path, json=payload)
        assert r.status_code == 403
        assert r.json()["error"]["code"] == "CSRF_FAILED"


def test_csrf_mismatch_rejected(db_ready, stub_pipeline):
    with TestClient(create_app()) as c:
        init_session(c)
        r = c.post(
            "/api/v1/chat",
            json={"question": "hi"},
            headers={"X-CSRF-Token": "tampered"},
        )
        assert r.status_code == 403
        assert r.json()["error"]["code"] == "CSRF_FAILED"


# ---------------------------------------------------------------------------
# Rate limiting
# ---------------------------------------------------------------------------
def test_chat_rate_limit_enforced(db_ready, stub_pipeline, monkeypatch):
    """Patch limiter to a tiny bucket so we don't need 21 real requests."""
    from app.api import deps as deps_mod

    # Replace live limiter with a fresh, tiny one bound to the same key rule
    from app.services.rate_limit import RateLimiter

    tiny = RateLimiter(rate=2, per_seconds=60.0)
    monkeypatch.setattr(deps_mod, "_chat_limiter", tiny)

    with TestClient(create_app()) as c:
        _, csrf = init_session(c)
        h = {"X-CSRF-Token": csrf}

        for _ in range(2):
            r = c.post("/api/v1/chat", json={"question": "hi?"}, headers=h)
            assert r.status_code == 200, r.text

        r = c.post("/api/v1/chat", json={"question": "hi?"}, headers=h)
        assert r.status_code == 429
        assert r.json()["error"]["code"] == "RATE_LIMITED"


# ---------------------------------------------------------------------------
# Error envelope shape
# ---------------------------------------------------------------------------
def test_not_found_uses_error_envelope(db_ready):
    with TestClient(create_app()) as c:
        r = c.get(f"/api/v1/documents/{uuid.uuid4()}")
        assert r.status_code == 404
        body = r.json()
        assert "error" in body
        assert body["error"]["code"] == "NOT_FOUND"
        assert "message" in body["error"]


def test_no_stack_trace_in_response(monkeypatch, db_ready, stub_pipeline):
    """Malformed body should produce 422 envelope, not traceback."""
    with TestClient(create_app()) as c:
        _, csrf = init_session(c)
        r = c.post(
            "/api/v1/chat",
            json={"question": ""},  # violates min_length=1
            headers={"X-CSRF-Token": csrf},
        )
        assert r.status_code == 422
        body = r.json()
        assert body["error"]["code"] == "REQUEST_VALIDATION_ERROR"
        assert "Traceback" not in r.text