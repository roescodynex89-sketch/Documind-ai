"""Source/citation schemas."""
from __future__ import annotations

import uuid

from pydantic import BaseModel


class ChunkSource(BaseModel):
    chunk_id: uuid.UUID
    chunk_index: int
    page_number: int | None
    page_end: int | None
    section: str | None
    content_preview: str


class DocumentSourcesResponse(BaseModel):
    document_id: uuid.UUID
    filename: str
    file_type: str
    total_chunks: int
    chunks: list[ChunkSource]