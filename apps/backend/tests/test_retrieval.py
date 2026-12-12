"""Retriever tests. DB-dependent — skip cleanly if TEST_DATABASE_URL unset."""
from __future__ import annotations

import uuid

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.models.chunk import DocumentChunk
from app.models.document import Document
from app.models.enums import DocumentStatus, DocumentType
from app.rag.retriever import Retriever

DIM = settings.GEMINI_EMBEDDING_DIMENSION


@pytest_asyncio.fixture
async def db(db_url):
    """Real async session against TEST_DATABASE_URL. Rolls back after test."""
    engine = create_async_engine(db_url, pool_pre_ping=True)
    maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with maker() as session:
        try:
            yield session
        finally:
            await session.rollback()
    await engine.dispose()


async def _seed_doc(db: AsyncSession, *, name: str, dtype: DocumentType, sid: str | None) -> Document:
    doc = Document(
        filename=name,
        original_filename=name,
        file_type="txt",
        file_size=100,
        document_type=dtype,
        session_id=sid,
        status=DocumentStatus.COMPLETED,
        total_pages=1,
        total_chunks=1,
    )
    db.add(doc)
    await db.flush()
    return doc


async def _seed_chunk(db: AsyncSession, doc: Document, embedding: list[float], content: str):
    chunk = DocumentChunk(
        document_id=doc.id,
        chunk_index=0,
        content=content,
        page_number=1,
        page_end=1,
        chunk_metadata={"source_filename": doc.filename},
        embedding=embedding,
    )
    db.add(chunk)
    await db.flush()
    return chunk


def _unit_vec(dim: int, idx: int) -> list[float]:
    v = [0.0] * dim
    v[idx] = 1.0
    return v


@pytest.mark.asyncio
async def test_retrieve_returns_similar_chunks(db: AsyncSession):
    doc = await _seed_doc(db, name="t.txt", dtype=DocumentType.DEMO, sid=None)
    await _seed_chunk(db, doc, _unit_vec(DIM, 0), "alpha")
    await db.commit()

    r = Retriever(top_k=5, score_threshold=0.9)
    results = await r.retrieve(db, _unit_vec(DIM, 0))
    assert len(results) >= 1
    assert results[0].content == "alpha"
    assert results[0].similarity > 0.99


@pytest.mark.asyncio
async def test_retrieve_threshold_filters_low_similarity(db: AsyncSession):
    doc = await _seed_doc(db, name="t2.txt", dtype=DocumentType.DEMO, sid=None)
    await _seed_chunk(db, doc, _unit_vec(DIM, 0), "alpha")
    await db.commit()

    r = Retriever(top_k=5, score_threshold=0.99)
    results = await r.retrieve(db, _unit_vec(DIM, 1))  # orthogonal -> sim 0
    assert results == []


@pytest.mark.asyncio
async def test_session_isolation_uploads(db: AsyncSession):
    demo = await _seed_doc(db, name="demo.txt", dtype=DocumentType.DEMO, sid=None)
    await _seed_chunk(db, demo, _unit_vec(DIM, 0), "demo content")

    up_a = await _seed_doc(db, name="a.txt", dtype=DocumentType.UPLOAD, sid="sess-a")
    await _seed_chunk(db, up_a, _unit_vec(DIM, 0), "private A")

    up_b = await _seed_doc(db, name="b.txt", dtype=DocumentType.UPLOAD, sid="sess-b")
    await _seed_chunk(db, up_b, _unit_vec(DIM, 0), "private B")
    await db.commit()

    r = Retriever(top_k=10, score_threshold=0.5)
    results_a = await r.retrieve(db, _unit_vec(DIM, 0), session_id="sess-a")
    contents = {c.content for c in results_a}
    assert "demo content" in contents
    assert "private A" in contents
    assert "private B" not in contents


@pytest.mark.asyncio
async def test_document_id_filter(db: AsyncSession):
    d1 = await _seed_doc(db, name="1.txt", dtype=DocumentType.DEMO, sid=None)
    await _seed_chunk(db, d1, _unit_vec(DIM, 0), "one")
    d2 = await _seed_doc(db, name="2.txt", dtype=DocumentType.DEMO, sid=None)
    await _seed_chunk(db, d2, _unit_vec(DIM, 0), "two")
    await db.commit()

    r = Retriever(top_k=10, score_threshold=0.5)
    results = await r.retrieve(db, _unit_vec(DIM, 0), document_ids=[d1.id])
    assert {c.content for c in results} == {"one"}