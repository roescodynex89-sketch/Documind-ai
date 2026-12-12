"""Document ingestion orchestration.

Pipeline (per spec §5):
    Upload → Validate → Parse → Extract → Chunk → Embed → Store in Neon.

Each step is delegated:
  - validation: utils/files.py
  - parsing:    rag/loaders/
  - chunking:   rag/chunker.py
  - embedding:  rag/embedding_service.py
  - storage:    utils/storage.py (originals)

Failure handling: any exception → Document.status = FAILED, error_message set,
exception re-raised for the route to map to HTTP. Never silently skipped.
"""
from __future__ import annotations

import logging
import uuid
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import (
    AppError,
    CorruptedFileError,
    EmptyDocumentError,
    UnsupportedFileError,
)
from app.models.chunk import DocumentChunk
from app.models.document import Document
from app.models.enums import DocumentStatus, DocumentType
from app.rag.chunker import chunk_document
from app.rag.embedding_service import EmbeddingService
from app.rag.loaders.docx_loader import load_docx
from app.rag.loaders.pdf_loader import load_pdf
from app.rag.loaders.txt_loader import load_txt
from app.repositories.chunk_repo import ChunkRepository
from app.repositories.document_repo import DocumentRepository
from app.utils.files import detect_extension, sanitize_filename, sniff_mime, validate_file_size
from app.utils.storage import StorageBackend, get_storage

logger = logging.getLogger(__name__)

_LOADER_MAP = {
    "pdf": load_pdf,
    "docx": load_docx,
    "txt": load_txt,
}


class DocumentService:
    def __init__(
        self,
        db: AsyncSession,
        *,
        storage: StorageBackend | None = None,
        embedder: EmbeddingService | None = None,
    ) -> None:
        self.db = db
        self.storage = storage or get_storage()
        self.embedder = embedder or EmbeddingService()
        self.doc_repo = DocumentRepository(db)
        self.chunk_repo = ChunkRepository(db)

    async def ingest_upload(
        self,
        *,
        filename: str,
        data: bytes,
        session_id: str,
    ) -> Document:
        """Ingest a visitor upload. Returns the created Document (COMPLETED)."""
        return await self._ingest(
            raw_filename=filename,
            data=data,
            doc_type=DocumentType.UPLOAD,
            session_id=session_id,
        )

    async def ingest_demo(
        self,
        *,
        filename: str,
        data: bytes,
    ) -> Document:
        """Ingest a seeded demo doc. session_id always NULL."""
        return await self._ingest(
            raw_filename=filename,
            data=data,
            doc_type=DocumentType.DEMO,
            session_id=None,
        )

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------
    async def _ingest(
        self,
        *,
        raw_filename: str,
        data: bytes,
        doc_type: DocumentType,
        session_id: str | None,
    ) -> Document:
        # --- Validate ---
        safe_name = sanitize_filename(raw_filename)
        ext = detect_extension(safe_name)
        validate_file_size(len(data), settings.max_upload_bytes)
        sniff_mime(safe_name, data)  # content verification

        # --- Create PENDING doc record (gives us the UUID for storage key) ---
        doc = Document(
            filename=safe_name,
            original_filename=raw_filename[:255],
            file_type=ext.lstrip("."),
            file_size=len(data),
            document_type=doc_type,
            session_id=session_id,
            status=DocumentStatus.PROCESSING,
            total_pages=0,
            total_chunks=0,
        )
        await self.doc_repo.create(doc)
        await self.db.flush()

        storage_key = f"{doc.id}{ext}"

        try:
            # --- Persist original ---
            stored_path = self.storage.save(storage_key, data)
            doc.storage_path = stored_path

            # --- Parse ---
            loader = _LOADER_MAP[doc.file_type]
            parsed = loader(data)
            doc.total_pages = parsed.total_pages

            # --- Chunk ---
            chunks = chunk_document(
                parsed,
                source_filename=doc.filename,
                document_id=str(doc.id),
            )
            if not chunks:
                raise EmptyDocumentError("Document produced no chunks after splitting.")

            # --- Embed (batched inside service) ---
            vectors = await self.embedder.embed_documents([c.content for c in chunks])
            if len(vectors) != len(chunks):
                raise AppError("Embedding count mismatch during ingestion.")

            # --- Persist chunks ---
            chunk_rows = [
                DocumentChunk(
                    document_id=doc.id,
                    chunk_index=c.chunk_index,
                    content=c.content,
                    page_number=c.page_number,
                    page_end=c.page_end,
                    chunk_metadata=c.chunk_metadata,
                    embedding=vec,
                )
                for c, vec in zip(chunks, vectors)
            ]
            await self.chunk_repo.bulk_insert(chunk_rows)

            doc.total_chunks = len(chunk_rows)
            doc.status = DocumentStatus.COMPLETED
            doc.error_message = None
            await self.db.flush()
            return doc

        except (UnsupportedFileError, CorruptedFileError, EmptyDocumentError) as exc:
            await self._mark_failed(doc, exc)
            raise
        except Exception as exc:  # noqa: BLE001
            logger.exception("Ingestion failed for %s", safe_name)
            await self._mark_failed(doc, exc)
            raise

    async def _mark_failed(self, doc: Document, exc: Exception) -> None:
        doc.status = DocumentStatus.FAILED
        doc.error_message = str(exc)[:2000]
        try:
            await self.db.flush()
        except Exception:  # noqa: BLE001
            await self.db.rollback()

    async def delete_document(self, doc: Document) -> None:
        """Delete chunks + row + stored file. Caller enforces ownership."""
        if doc.storage_path:
            try:
                key = Path(doc.storage_path).name
                self.storage.delete(key)
            except Exception:  # noqa: BLE001
                logger.warning("Could not delete stored file for %s", doc.id)
        await self.chunk_repo.delete_by_document(doc.id)
        await self.doc_repo.delete(doc)