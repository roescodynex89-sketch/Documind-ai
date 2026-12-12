"""Gemini embedding service.

Wraps `google-genai` SDK for document + query embeddings.

Design contract (from spec):
  - Model + output dimension come from settings, never hardcoded.
  - Documents use task_type=RETRIEVAL_DOCUMENT.
  - Queries use task_type=RETRIEVAL_QUERY.
  - Every returned vector is asserted to match settings.GEMINI_EMBEDDING_DIMENSION.
  - Retries on transient errors (rate limit, 5xx, timeouts) with exponential
    backoff + jitter. Non-retryable errors (auth, invalid input) fail fast.
  - NEVER returns fake/placeholder vectors. If Gemini fails, we raise.

Async note: google-genai's sync client is wrapped via `asyncio.to_thread`
because the SDK does not (yet) ship a native async client for embed_content.
This keeps the FastAPI event loop unblocked and preserves the async API
surface used elsewhere in the pipeline.
"""
from __future__ import annotations

import asyncio
import logging
import random
from typing import Iterable, Literal, Sequence

from google import genai
from google.genai import types
from google.genai.errors import ClientError, ServerError

from app.core.config import settings
from app.core.errors import ExternalServiceError, ValidationError

logger = logging.getLogger(__name__)

TaskType = Literal["RETRIEVAL_DOCUMENT", "RETRIEVAL_QUERY"]

# Gemini batch limits: gemini-embedding-001 accepts up to 250 texts per request
# with a 20k total token cap. We conservatively cap by count; the SDK/API
# enforces token limits and returns 400 if exceeded.
_MAX_BATCH_SIZE = 100
_MAX_RETRIES = 4
_BASE_BACKOFF_SECONDS = 1.0
_MAX_BACKOFF_SECONDS = 30.0

# Errors worth retrying: rate limit (429), server errors (5xx), timeouts
_RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class EmbeddingService:
    """Reusable async embedding facade for ingestion + retrieval."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        dimension: int | None = None,
    ) -> None:
        self._client = genai.Client(api_key=api_key or settings.GEMINI_API_KEY)
        self._model = model or settings.GEMINI_EMBEDDING_MODEL
        self._dim = dimension or settings.GEMINI_EMBEDDING_DIMENSION

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        """Embed a batch of document chunks for storage.

        Returns one vector per input, in order. Empty inputs raise.
        """
        texts = self._validate_texts(texts, what="document")
        return await self._embed_batched(texts, task_type="RETRIEVAL_DOCUMENT")

    async def embed_query(self, text: str) -> list[float]:
        """Embed a single user question for retrieval."""
        text = text.strip()
        if not text:
            raise ValidationError("Cannot embed an empty query.")
        vectors = await self._embed_batched([text], task_type="RETRIEVAL_QUERY")
        return vectors[0]

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------
    @staticmethod
    def _validate_texts(texts: Iterable[str], *, what: str) -> list[str]:
        cleaned: list[str] = []
        for i, t in enumerate(texts):
            if not isinstance(t, str):
                raise ValidationError(f"{what} item {i} is not a string.")
            if not t.strip():
                # Per spec: never send empty content. Caller bug.
                raise ValidationError(f"{what} item {i} is empty.")
            cleaned.append(t)
        if not cleaned:
            raise ValidationError(f"No {what} texts provided for embedding.")
        return cleaned

    async def _embed_batched(
        self, texts: list[str], *, task_type: TaskType
    ) -> list[list[float]]:
        """Split into batches, embed each with retry, stitch in order."""
        results: list[list[float]] = []
        for start in range(0, len(texts), _MAX_BATCH_SIZE):
            batch = texts[start : start + _MAX_BATCH_SIZE]
            vectors = await self._embed_one_batch(batch, task_type=task_type)
            results.extend(vectors)
        return results

    async def _embed_one_batch(
        self, batch: list[str], *, task_type: TaskType
    ) -> list[list[float]]:
        config = types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=self._dim,
        )

        last_exc: Exception | None = None
        for attempt in range(1, _MAX_RETRIES + 1):
            try:
                # SDK embed_content is sync -> run in thread, keep loop free
                response = await asyncio.to_thread(
                    self._client.models.embed_content,
                    model=self._model,
                    contents=batch,
                    config=config,
                )
                vectors = [list(emb.values) for emb in response.embeddings]
                self._assert_shapes(batch, vectors)
                return vectors

            except (ClientError, ServerError) as exc:
                status = getattr(exc, "status_code", None) or getattr(
                    exc, "code", None
                )
                if status not in _RETRYABLE_STATUS:
                    logger.error(
                        "Non-retryable embedding error (status=%s): %s", status, exc
                    )
                    raise ExternalServiceError(
                        f"Embedding API rejected request: {exc}"
                    ) from exc
                last_exc = exc
                logger.warning(
                    "Embedding attempt %d/%d failed (status=%s): %s",
                    attempt, _MAX_RETRIES, status, exc,
                )

            except Exception as exc:  # noqa: BLE001
                # Timeouts, connection resets, etc. Retry with backoff.
                last_exc = exc
                logger.warning(
                    "Embedding attempt %d/%d raised %s: %s",
                    attempt, _MAX_RETRIES, type(exc).__name__, exc,
                )

            if attempt < _MAX_RETRIES:
                delay = min(
                    _BASE_BACKOFF_SECONDS * (2 ** (attempt - 1)),
                    _MAX_BACKOFF_SECONDS,
                )
                delay += random.uniform(0, 0.5)  # jitter
                await asyncio.sleep(delay)

        raise ExternalServiceError(
            f"Embedding failed after {_MAX_RETRIES} attempts: {last_exc}"
        ) from last_exc

    def _assert_shapes(self, batch: list[str], vectors: list[list[float]]) -> None:
        if len(vectors) != len(batch):
            raise ExternalServiceError(
                f"Embedding count mismatch: sent {len(batch)}, got {len(vectors)}."
            )
        for i, vec in enumerate(vectors):
            if len(vec) != self._dim:
                raise ExternalServiceError(
                    f"Embedding dimension mismatch at item {i}: "
                    f"expected {self._dim}, got {len(vec)}. "
                    f"Check GEMINI_EMBEDDING_MODEL supports output_dimensionality."
                )
            if not vec:
                raise ExternalServiceError(f"Empty embedding vector at item {i}.")