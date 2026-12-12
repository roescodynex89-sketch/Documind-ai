"""Document schemas."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    filename: str
    original_filename: str
    file_type: str
    file_size: int
    document_type: Literal["DEMO", "UPLOAD"]
    status: Literal["PENDING", "PROCESSING", "COMPLETED", "FAILED"]
    total_pages: int
    total_chunks: int
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime


class DocumentStatusResponse(BaseModel):
    id: uuid.UUID
    status: str
    total_chunks: int
    error_message: str | None = None


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total: int