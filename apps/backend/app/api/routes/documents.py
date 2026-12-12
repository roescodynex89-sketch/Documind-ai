"""Document management routes."""
from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, File, Request, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import (
    CsrfOK,
    OptionalSessionId,
    SessionId,
    enforce_upload_rate,
)
from app.core.errors import ForbiddenError, NotFoundError
from app.db.session import get_db
from app.models.enums import DocumentStatus, DocumentType
from app.repositories.document_repo import DocumentRepository
from app.schemas.document import (
    DocumentListResponse,
    DocumentResponse,
    DocumentStatusResponse,
)
from app.services.document_service import DocumentService

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(enforce_upload_rate)],
    summary="Upload and ingest a document",
)
async def upload_document(
    request: Request,
    file: Annotated[UploadFile, File(...)],
    session_id: SessionId,
    _csrf: CsrfOK,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DocumentResponse:
    data = await file.read()
    svc = DocumentService(db)
    doc = await svc.ingest_upload(
        filename=file.filename or "upload.bin",
        data=data,
        session_id=session_id,
    )
    await db.commit()
    return DocumentResponse.model_validate(doc)


@router.get(
    "",
    response_model=DocumentListResponse,
    summary="List visible documents (demo + own uploads)",
)
async def list_documents(
    session_id: OptionalSessionId,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DocumentListResponse:
    repo = DocumentRepository(db)
    docs = await repo.list_visible(session_id)
    return DocumentListResponse(
        documents=[DocumentResponse.model_validate(d) for d in docs],
        total=len(docs),
    )


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
    summary="Get document metadata",
)
async def get_document(
    document_id: uuid.UUID,
    session_id: OptionalSessionId,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DocumentResponse:
    repo = DocumentRepository(db)
    doc = await repo.get_by_id(document_id)
    if doc is None:
        raise NotFoundError("Document not found.")
    if doc.document_type == DocumentType.UPLOAD and doc.session_id != session_id:
        raise NotFoundError("Document not found.")  # do not leak existence
    return DocumentResponse.model_validate(doc)


@router.get(
    "/{document_id}/status",
    response_model=DocumentStatusResponse,
    summary="Lightweight ingestion status",
)
async def get_document_status(
    document_id: uuid.UUID,
    session_id: OptionalSessionId,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> DocumentStatusResponse:
    repo = DocumentRepository(db)
    doc = await repo.get_by_id(document_id)
    if doc is None or (
        doc.document_type == DocumentType.UPLOAD and doc.session_id != session_id
    ):
        raise NotFoundError("Document not found.")
    return DocumentStatusResponse(
        id=doc.id,
        status=doc.status.value,
        total_chunks=doc.total_chunks,
        error_message=doc.error_message,
    )


@router.delete(
    "/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a visitor-uploaded document",
)
async def delete_document(
    document_id: uuid.UUID,
    session_id: SessionId,
    _csrf: CsrfOK,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    repo = DocumentRepository(db)
    doc = await repo.get_by_id(document_id)
    if doc is None:
        raise NotFoundError("Document not found.")
    if doc.document_type == DocumentType.DEMO:
        raise ForbiddenError("Demo documents cannot be deleted.")
    if doc.session_id != session_id:
        raise NotFoundError("Document not found.")
    svc = DocumentService(db)
    await svc.delete_document(doc)
    await db.commit()