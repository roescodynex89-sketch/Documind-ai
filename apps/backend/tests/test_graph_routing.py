"""LangGraph routing tests. Fully mocked — no DB, no Gemini."""
from __future__ import annotations

import uuid

import pytest

from app.graphs import nodes
from app.graphs.rag_graph import build_rag_graph
from app.graphs.state import RAGState
from app.rag.retriever import RetrievedChunk


def _chunk(sim: float = 0.9, page: int | None = 1) -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id=uuid.uuid4(),
        document_id=uuid.uuid4(),
        content="The auth flow uses JWT tokens.",
        page_number=page,
        page_end=page,
        chunk_index=0,
        chunk_metadata={"source_filename": "auth.pdf"},
        similarity=sim,
        source_filename="auth.pdf",
        file_type="pdf",
    )


class FakeEmbedder:
    async def embed_query(self, text: str) -> list[float]:
        return [0.1] * 1536


class FakeRetriever:
    def __init__(self, chunks):
        self._chunks = chunks

    async def retrieve(self, db, qvec, **kw):
        return self._chunks


async def _fake_llm_grounded(system: str, user: str) -> str:
    assert "auth.pdf" in user
    return "Auth uses JWT tokens [auth.pdf p.1]."


async def _fake_llm_not_found(system: str, user: str) -> str:
    return "Not found in the provided documents."


async def _run(chunks, llm) -> dict:
    graph = build_rag_graph(
        embedder=FakeEmbedder(),
        retriever=FakeRetriever(chunks),
        llm=llm,
        db=None,  # FakeRetriever ignores db
    )
    return await graph.ainvoke(
        {"question": "How is auth implemented?", "session_id": "s1"}
    )


@pytest.mark.asyncio
async def test_graph_generates_grounded_answer():
    out = await _run([_chunk(0.9)], _fake_llm_grounded)
    assert out["found"] is True
    assert "JWT" in out["answer"]
    assert out["sources"][0]["filename"] == "auth.pdf"


@pytest.mark.asyncio
async def test_graph_not_found_when_no_chunks():
    out = await _run([], _fake_llm_grounded)
    assert out["found"] is False
    assert out["answer"] == nodes.NOT_FOUND_MESSAGE
    assert out["sources"] == []


@pytest.mark.asyncio
async def test_graph_not_found_when_all_below_threshold():
    out = await _run([_chunk(sim=0.1)], _fake_llm_grounded)
    assert out["found"] is False


@pytest.mark.asyncio
async def test_graph_not_found_when_llm_says_not_found():
    out = await _run([_chunk(0.9)], _fake_llm_not_found)
    assert out["found"] is False
    assert out["answer"] == nodes.NOT_FOUND_MESSAGE


@pytest.mark.asyncio
async def test_validate_question_rejects_empty():
    graph = build_rag_graph(
        embedder=FakeEmbedder(),
        retriever=FakeRetriever([]),
        llm=_fake_llm_grounded,
        db=None,
    )
    from app.core.errors import ValidationError
    with pytest.raises(ValidationError):
        await graph.ainvoke({"question": "   "})


@pytest.mark.asyncio
async def test_context_preserves_page_number():
    out = await _run([_chunk(0.9, page=42)], _fake_llm_grounded)
    assert out["sources"][0]["page_number"] == 42