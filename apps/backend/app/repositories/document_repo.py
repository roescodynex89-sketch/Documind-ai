"""Document CRUD + ownership queries."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.enums import DocumentStatus, DocumentType


class DocumentRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, doc: Document) -> Document:
        self.db.add(doc)
        await self.db.flush()
        return doc

    async def get_by_id(self, doc_id: uuid.UUID) -> Document | None:
        return await self.db.get(Document, doc_id)

    async def list_visible(
        self, session_id: str | None
    ) -> list[Document]:
        """Demo docs + caller's uploads. Sorted newest first."""
        from sqlalchemy import or_

        stmt = select(Document).where(Document.status != DocumentStatus.PENDING)
        clauses = [Document.document_type == DocumentType.DEMO]
        if session_id:
            clauses.append(
                (Document.document_type == DocumentType.UPLOAD)
                & (Document.session_id == session_id)
            )
        stmt = stmt.where(or_(*clauses)).order_by(Document.created_at.desc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def demo_document_by_filename(self, filename: str) -> Document | None:
        stmt = (
            select(Document)
            .where(Document.document_type == DocumentType.DEMO)
            .where(Document.filename == filename)
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def delete(self, doc: Document) -> None:
        await self.db.delete(doc)
        await self.db.flush()