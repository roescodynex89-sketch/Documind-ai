"""Embedding service tests.

Default path: mocked `genai.Client` — no network, no API key needed.
Opt-in: `pytest -m live` (or env GEMINI_API_KEY + DOCUMIND_LIVE=1) hits real API.
"""
from __future__ import annotations

import os
from unittest.mock import MagicMock, patch

import pytest
from google.genai.errors import ClientError, ServerError

from app.core.config import settings
from app.core.errors import ExternalServiceError, ValidationError
from app.rag.embedding_service import EmbeddingService

DIM = settings.GEMINI_EMBEDDING_DIMENSION


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _fake_response(n: int, dim: int = DIM):
    """Build a response shaped like google-genai's embed_content."""
    resp = MagicMock()
    resp.embeddings = [
        MagicMock(values=[0.01 * (i + 1)] * dim) for i in range(n)
    ]
    return resp


def _make_service() -> EmbeddingService:
    return EmbeddingService(
        api_key="test-key",
        model=settings.GEMINI_EMBEDDING_MODEL,
        dimension=DIM,
    )


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_embed_query_rejects_empty():
    svc = _make_service()
    with pytest.raises(ValidationError):
        await svc.embed_query("   ")


@pytest.mark.asyncio
async def test_embed_documents_rejects_empty_list():
    svc = _make_service()
    with pytest.raises(ValidationError):
        await svc.embed_documents([])


@pytest.mark.asyncio
async def test_embed_documents_rejects_blank_item():
    svc = _make_service()
    with pytest.raises(ValidationError):
        await svc.embed_documents(["good", "   "])


# ---------------------------------------------------------------------------
# Success paths (mocked)
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_embed_query_returns_correct_dimension():
    svc = _make_service()
    with patch.object(svc._client.models, "embed_content", return_value=_fake_response(1)):
        vec = await svc.embed_query("What is authentication?")
    assert len(vec) == DIM
    assert all(isinstance(x, float) for x in vec[:5])


@pytest.mark.asyncio
async def test_embed_documents_preserves_order_and_count():
    svc = _make_service()
    texts = ["alpha", "beta", "gamma"]
    with patch.object(
        svc._client.models, "embed_content", return_value=_fake_response(3)
    ):
        vectors = await svc.embed_documents(texts)
    assert len(vectors) == 3
    # Different fake values per index — order preserved
    assert vectors[0][0] != vectors[1][0]


@pytest.mark.asyncio
async def test_embed_documents_uses_retrieval_document_task():
    svc = _make_service()
    captured: dict = {}

    def fake_embed(**kwargs):
        captured.update(kwargs)
        return _fake_response(1)

    with patch.object(svc._client.models, "embed_content", side_effect=fake_embed):
        await svc.embed_documents(["hello"])

    assert captured["config"].task_type == "RETRIEVAL_DOCUMENT"
    assert captured["config"].output_dimensionality == DIM


@pytest.mark.asyncio
async def test_embed_query_uses_retrieval_query_task():
    svc = _make_service()
    captured: dict = {}

    def fake_embed(**kwargs):
        captured.update(kwargs)
        return _fake_response(1)

    with patch.object(svc._client.models, "embed_content", side_effect=fake_embed):
        await svc.embed_query("hello?")

    assert captured["config"].task_type == "RETRIEVAL_QUERY"


# ---------------------------------------------------------------------------
# Batch splitting
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_large_batch_is_split():
    svc = _make_service()
    texts = [f"chunk {i}" for i in range(250)]  # > _MAX_BATCH_SIZE (100)
    calls: list[int] = []

    def fake_embed(**kwargs):
        n = len(kwargs["contents"])
        calls.append(n)
        return _fake_response(n)

    with patch.object(svc._client.models, "embed_content", side_effect=fake_embed):
        vectors = await svc.embed_documents(texts)

    assert len(vectors) == 250
    assert sum(calls) == 250
    assert all(c <= 100 for c in calls)
    assert len(calls) == 3  # 100 + 100 + 50


# ---------------------------------------------------------------------------
# Dimension enforcement
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_wrong_dimension_raises():
    svc = _make_service()
    bad = _fake_response(1, dim=DIM - 1)
    with patch.object(svc._client.models, "embed_content", return_value=bad):
        with pytest.raises(ExternalServiceError, match="dimension mismatch"):
            await svc.embed_query("hello")


@pytest.mark.asyncio
async def test_count_mismatch_raises():
    svc = _make_service()
    bad = _fake_response(2)  # sent 1, got 2
    with patch.object(svc._client.models, "embed_content", return_value=bad):
        with pytest.raises(ExternalServiceError, match="count mismatch"):
            await svc.embed_query("hello")


# ---------------------------------------------------------------------------
# Retry behavior
# ---------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_retries_on_rate_limit_then_succeeds():
    svc = _make_service()
    err = ClientError(429, {"error": {"message": "rate limited"}})

    call_count = {"n": 0}

    def flaky(**kwargs):
        call_count["n"] += 1
        if call_count["n"] < 3:
            raise err
        return _fake_response(1)

    with patch.object(svc._client.models, "embed_content", side_effect=flaky), \
         patch("app.rag.embedding_service.asyncio.sleep", return_value=None):
        vec = await svc.embed_query("hello")

    assert len(vec) == DIM
    assert call_count["n"] == 3


@pytest.mark.asyncio
async def test_gives_up_after_max_retries():
    svc = _make_service()
    err = ServerError(503, {"error": {"message": "unavailable"}})

    with patch.object(svc._client.models, "embed_content", side_effect=err), \
         patch("app.rag.embedding_service.asyncio.sleep", return_value=None):
        with pytest.raises(ExternalServiceError, match="after 4 attempts"):
            await svc.embed_query("hello")


@pytest.mark.asyncio
async def test_non_retryable_error_fails_fast():
    svc = _make_service()
    err = ClientError(400, {"error": {"message": "bad input"}})
    call_count = {"n": 0}

    def fail(**kwargs):
        call_count["n"] += 1
        raise err

    with patch.object(svc._client.models, "embed_content", side_effect=fail), \
         patch("app.rag.embedding_service.asyncio.sleep", return_value=None):
        with pytest.raises(ExternalServiceError, match="rejected request"):
            await svc.embed_query("hello")

    assert call_count["n"] == 1  # no retry on 400


# ---------------------------------------------------------------------------
# Opt-in live test (real Gemini API)
# ---------------------------------------------------------------------------
@pytest.mark.skipif(
    not os.getenv("DOCUMIND_LIVE") or not os.getenv("GEMINI_API_KEY"),
    reason="Set DOCUMIND_LIVE=1 + GEMINI_API_KEY to run live embedding test.",
)
@pytest.mark.asyncio
async def test_live_embed_query_real_dimension():
    svc = _make_service()
    vec = await svc.embed_query("What is retrieval augmented generation?")
    assert len(vec) == DIM
    assert any(abs(x) > 1e-6 for x in vec)