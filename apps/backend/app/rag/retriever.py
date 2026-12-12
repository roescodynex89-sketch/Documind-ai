"""pgvector cosine similarity retrieval.

Uses `DocumentChunk.embedding.cosine_distance(query_vec)` which emits the
`<=>` operator. Our HNSW index is built with `vector_cosine_ops` — matching
operator/opclass is required for Postgres to use the index [citation:1][citation:7].

Returns RetrievedChunk objects with *actual* DB metadata. No fabrication.
"""
from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.chunk import DocumentChunk
from app.models.document import Document

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class RetrievedChunk:
    chunk_id: uuid.UUID
    document_id: uuid.UUID
    content: str
    page_number: int | None
    page_end: int | None
    chunk_index: int
    chunk_metadata: dict[str, Any]
    # Similarity = 1 - cosine_distance (higher is better, range ~[0,1])
    similarity: float
    source_filename: str
    file_type: str


class Retriever:
    """Cosine-similarity retriever over document_chunks."""

    def __init__(
        self,
        *,
        top_k: int | None = None,
        score_threshold: float | None = None,
    ) -> None:
        self.top_k = top_k or settings.RETRIEVAL_TOP_K
        self.score_threshold = (
            score_threshold
            if score_threshold is not None
            else settings.RETRIEVAL_SCORE_THRESHOLD
        )

    async def retrieve(
        self,
        db: AsyncSession,
        query_embedding: list[float],
        *,
        document_ids: list[uuid.UUID] | None = None,
        session_id: str | None = None,
        include_demo: bool = True,
    ) -> list[RetrievedChunk]:
        """Return top-K chunks above threshold, filtered by ownership.

        Ownership rule:
          - Demo docs (document_type=DEMO): always visible (include_demo=True).
          - Upload docs: only visible if session_id matches the caller.
        """
        if not query_embedding:
            return []

        distance = DocumentChunk.embedding.cosine_distance(query_embedding).label(
            "distance"
        )

        stmt = (
            select(DocumentChunk, Document, distance)
            .join(Document, Document.id == DocumentChunk.document_id)
            .where(Document.status == "COMPLETED")
        )

        # Ownership / visibility filter
        if document_ids:
            # Caller explicitly narrowed scope
            stmt = stmt.where(Document.id.in_(document_ids))
        else:
            from sqlalchemy import or_

            from app.models.enums import DocumentType

            visibility = []
            if include_demo:
                visibility.append(Document.document_type == DocumentType.DEMO)
            if session_id:
                visibility.append(
                    (Document.document_type == DocumentType.UPLOAD)
                    & (Document.session_id == session_id)
                )
            if not visibility:
                return []
            stmt = stmt.where(or_(*visibility))

        stmt = stmt.order_by(distance).limit(self.top_k)

        result = await db.execute(stmt)
        rows = result.all()

        chunks: list[RetrievedChunk] = []
        for chunk, doc, dist in rows:
            # pgvector cosine distance in [0, 2]; similarity = 1 - dist
            similarity = 1.0 - float(dist)
            if similarity < self.score_threshold:
                continue
            chunks.append(
                RetrievedChunk(
                    chunk_id=chunk.id,
                    document_id=chunk.document_id,
                    content=chunk.content,
                    page_number=chunk.page_number,
                    page_end=chunk.page_end,
                    chunk_index=chunk.chunk_index,
                    chunk_metadata=chunk.chunk_metadata or {},
                    similarity=similarity,
                    source_filename=doc.filename,
                    file_type=doc.file_type,
                )
            )

        logger.info(
            "Retrieved %d/%d chunks above threshold %.2f (top_k=%d)",
            len(chunks), len(rows), self.score_threshold, self.top_k,
        )
        return chunks