"""Document route tests — DB + mocked embedder."""
from __future__ import annotations

import os
import uuid

import pytest
from fastapi.testclient import TestClient

from tests.conftest import init_session


@pytest.fixture()
def db_ready(db_url, monkeypatch):
    """Stub the embedder so uploads don't call Gemini in CI."""
    from app.rag import embedding_service as es

    async def fake_embed(self, texts):
        dim = 1536
        return [[0.01] * dim for _ in texts]

    async def fake_embed_q(self, text):
        return [0.01] * 1536

    monkeypatch.setattr(es.EmbeddingService, "embed_documents", fake_embed)
    monkeypatch.setattr(es.EmbeddingService, "embed_query", fake_embed_q)
    return True


def _upload(client: TestClient, csrf: str, filename: str, data: bytes):
    return client.post(
        "/api/v1/documents/upload",
        files={"file": (filename, data, "text/plain")},
        headers={"X-CSRF-Token": csrf},
    )


def test_upload_requires_csrf(db_ready):
    from app.main import create_app
    with TestClient(create_app()) as c:
        init_session(c)
        resp = c.post(
            "/api/v1/documents/upload",
            files={"file": ("a.txt", b"hello", "text/plain")},
        )
        assert resp.status_code == 403
        assert resp.json()["error"]["code"] == "CSRF_FAILED"


def test_upload_rejects_unsupported_extension(db_ready):
    from app.main import create_app
    with TestClient(create_app()) as c:
        _, csrf = init_session(c)
        resp = _upload(c, csrf, "malware.exe", b"MZ")
        assert resp.status_code == 415


def test_upload_txt_ingests(db_ready):
    from app.main import create_app
    with TestClient(create_app()) as c:
        _, csrf = init_session(c)
        payload = b"DocuMind sample text. " * 200
        resp = _upload(c, csrf, "note.txt", payload)
        assert resp.status_code == 201, resp.text
        body = resp.json()
        assert body["status"] == "COMPLETED"
        assert body["total_chunks"] >= 1
        assert body["document_type"] == "UPLOAD"


def test_demo_document_cannot_be_deleted(db_ready):
    """Requires seeded demo docs. Skips if seed not run."""
    from app.main import create_app
    from app.db.session import AsyncSessionLocal
    from app.models.document import Document
    from app.models.enums import DocumentType
    from sqlalchemy import select
    import asyncio

    async def get_demo_id():
        async with AsyncSessionLocal() as db:
            res = await db.execute(
                select(Document).where(Document.document_type == DocumentType.DEMO).limit(1)
            )
            d = res.scalars().first()
            return str(d.id) if d else None

    demo_id = asyncio.run(get_demo_id())
    if not demo_id:
        pytest.skip("No demo docs — run `python -m app.scripts.seed_demo` first.")

    with TestClient(create_app()) as c:
        _, csrf = init_session(c)
        resp = c.delete(
            f"/api/v1/documents/{demo_id}",
            headers={"X-CSRF-Token": csrf},
        )
        assert resp.status_code == 403
        assert resp.json()["error"]["code"] == "FORBIDDEN"