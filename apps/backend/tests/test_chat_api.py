"""Chat route tests — mocked embedder + LLM."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import init_session


@pytest.fixture()
def mocked_pipeline(monkeypatch):
    """Stub embedder + LLM so chat doesn't hit Gemini."""
    from app.rag import embedding_service as es
    from app.services import gemini_llm as gl
    from app.rag.retriever import Retriever, RetrievedChunk
    import uuid

    async def fake_embed_docs(self, texts):
        return [[0.01] * 1536 for _ in texts]

    async def fake_embed_query(self, text):
        return [0.01] * 1536

    async def fake_retrieve(self, db, qvec, **kw):
        return [
            RetrievedChunk(
                chunk_id=uuid.uuid4(),
                document_id=uuid.uuid4(),
                content="Auth uses JWT tokens.",
                page_number=3,
                page_end=3,
                chunk_index=0,
                chunk_metadata={"source_filename": "auth.pdf"},
                similarity=0.9,
                source_filename="auth.pdf",
                file_type="pdf",
            )
        ]

    async def fake_llm(self, system, user):
        return "Auth uses JWT tokens [auth.pdf p.3]."

    monkeypatch.setattr(es.EmbeddingService, "embed_documents", fake_embed_docs)
    monkeypatch.setattr(es.EmbeddingService, "embed_query", fake_embed_query)
    monkeypatch.setattr(Retriever, "retrieve", fake_retrieve)
    monkeypatch.setattr(gl.GeminiLLM, "__call__", fake_llm)
    return True


@pytest.fixture()
def db_ready(db_url):
    return True


def test_chat_requires_csrf(db_ready):
    with TestClient(create_app()) as c:
        init_session(c)
        resp = c.post("/api/v1/chat", json={"question": "hi?"})
        assert resp.status_code == 403


def test_chat_returns_answer_with_sources(db_ready, mocked_pipeline):
    with TestClient(create_app()) as c:
        _, csrf = init_session(c)
        resp = c.post(
            "/api/v1/chat",
            json={"question": "How is auth implemented?"},
            headers={"X-CSRF-Token": csrf},
        )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["found"] is True
        assert body["answer"].startswith("Auth uses JWT")
        assert body["sources"][0]["filename"] == "auth.pdf"
        assert body["sources"][0]["page_number"] == 3


def test_chat_creates_and_lists_conversations(db_ready, mocked_pipeline):
    with TestClient(create_app()) as c:
        _, csrf = init_session(c)
        r1 = c.post("/api/v1/chat", json={"question": "first?"},
                    headers={"X-CSRF-Token": csrf})
        assert r1.status_code == 200
        conv_id = r1.json()["conversation_id"]

        lst = c.get("/api/v1/chat/conversations").json()
        assert lst["total"] >= 1
        assert any(x["id"] == conv_id for x in lst["conversations"])

        detail = c.get(f"/api/v1/chat/conversations/{conv_id}").json()
        assert len(detail["messages"]) == 2
        assert detail["messages"][0]["role"] == "user"
        assert detail["messages"][1]["role"] == "assistant"