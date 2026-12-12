"""Chat schemas."""
from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class SourceCitation(BaseModel):
    document_id: str
    chunk_id: str
    filename: str
    file_type: str
    page_number: int | None = None
    page_end: int | None = None
    section: str | None = None
    chunk_index: int
    similarity: float


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    conversation_id: uuid.UUID | None = None
    document_ids: list[uuid.UUID] | None = None


class RetrievalMetadata(BaseModel):
    top_k: int
    threshold: float
    chunks_returned: int


class ChatResponse(BaseModel):
    conversation_id: uuid.UUID
    answer: str
    found: bool
    sources: list[SourceCitation]
    retrieval: RetrievalMetadata


class MessageResponse(BaseModel):
    id: uuid.UUID
    role: str
    content: str
    sources: list[dict]
    created_at: datetime


class ConversationResponse(BaseModel):
    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationDetailResponse(ConversationResponse):
    messages: list[MessageResponse]


class ConversationListResponse(BaseModel):
    conversations: list[ConversationResponse]
    total: int