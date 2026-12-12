"""Sources / chunk inspection routes."""
from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import OptionalSessionId
from app.core.errors import NotFoundError
from app.db.session import get_db
from app.models.enums import DocumentType
from app.repositories.chunk_repo import ChunkRepository
from app.repositories.document_repo import DocumentRepository
from app.schemas.source import ChunkSource, DocumentSourcesResponse

router = APIRouter(prefix="/sources", tags=["sources"])


@router.get(
    "/{document_id}",
    response_model=DocumentSourcesResponse,
    summary="List chunk sources for a document",
)
async def get_sources(
    document_id: uuid.UUID,
    session_id: OptionalSessionId,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DocumentSourcesResponse:
    doc_repo = DocumentRepository(db)
    chunk_repo = ChunkRepository(db)

    doc = await doc_repo.get_by_id(document_id)
    if doc is None:
        raise NotFoundError("Document not found.")
    if doc.document_type == DocumentType.UPLOAD and doc.session_id != session_id:
        raise NotFoundError("Document not found.")

    chunks = await chunk_repo.list_by_document(doc.id)
    return DocumentSourcesResponse(
        document_id=doc.id,
        filename=doc.filename,
        file_type=doc.file_type,
        total_chunks=len(chunks),
        chunks=[
            ChunkSource(
                chunk_id=c.id,
                chunk_index=c.chunk_index,
                page_number=c.page_number,
                page_end=c.page_end,
                section=(c.chunk_metadata or {}).get("section"),
                content_preview=c.content[:200],
            )
            for c in chunks
        ],
    )