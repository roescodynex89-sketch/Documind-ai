"""Typed state for the RAG graph.

Uses TypedDict (LangGraph's recommended default) rather than Pydantic
because the state is internal and we don't need coercion at every node [citation:3].
"""
from __future__ import annotations

import uuid
from typing import Any, TypedDict

from app.rag.retriever import RetrievedChunk


class RAGState(TypedDict, total=False):
    # --- Input ---
    question: str
    conversation_id: uuid.UUID | None
    document_ids: list[uuid.UUID] | None
    session_id: str | None

    # --- Derived ---
    query_embedding: list[float]
    retrieved_chunks: list[RetrievedChunk]
    context: str
    sources: list[dict[str, Any]]

    # --- Output ---
    answer: str
    found: bool
    error: str | None