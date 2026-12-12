"""LangGraph node functions. Each node is a pure async function: state -> partial state.

Injected dependencies (retriever, embedder, llm) are bound via functools.partial
or closure in the graph builder, keeping nodes unit-testable.
"""
from __future__ import annotations

import logging
from typing import Awaitable, Callable

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import ExternalServiceError, ValidationError
from app.graphs.prompts import SYSTEM_PROMPT, build_context, build_user_prompt
from app.graphs.state import RAGState
from app.rag.embedding_service import EmbeddingService
from app.rag.retriever import Retriever

logger = logging.getLogger(__name__)

NOT_FOUND_MESSAGE = "Not found in the provided documents."


# ---------------------------------------------------------------------------
# Node: validate_question
# ---------------------------------------------------------------------------
async def validate_question(state: RAGState) -> RAGState:
    question = (state.get("question") or "").strip()
    if not question:
        raise ValidationError("Question is empty.")
    if len(question) > 2000:
        raise ValidationError("Question exceeds 2000 characters.")
    return {"question": question, "error": None}


# ---------------------------------------------------------------------------
# Node: generate_query_embedding
# ---------------------------------------------------------------------------
def make_embed_query_node(embedder: EmbeddingService):
    async def node(state: RAGState) -> RAGState:
        vec = await embedder.embed_query(state["question"])
        return {"query_embedding": vec}
    return node


# ---------------------------------------------------------------------------
# Node: retrieve_chunks
# ---------------------------------------------------------------------------
def make_retrieve_node(retriever: Retriever, db: AsyncSession):
    """Bind the AsyncSession at graph-build time.

    LangGraph invokes nodes with only `state`, so any per-request dependency
    (like the DB session) must be closed over here.
    """
    async def node(state: RAGState) -> RAGState:
        chunks = await retriever.retrieve(
            db,
            state["query_embedding"],
            document_ids=state.get("document_ids"),
            session_id=state.get("session_id"),
        )
        return {"retrieved_chunks": chunks}
    return node


# ---------------------------------------------------------------------------
# Node: evaluate_relevance (conditional router)
# ---------------------------------------------------------------------------
async def route_relevance(state: RAGState) -> str:
    """Conditional edge: 'generate' if relevant chunks exist, else 'not_found'."""
    chunks = state.get("retrieved_chunks") or []
    if not chunks:
        return "not_found"
    # Optional secondary gate: at least one chunk >= threshold already enforced
    # by Retriever, but we belt-and-suspenders here.
    if all(
        c.similarity < settings.RETRIEVAL_SCORE_THRESHOLD for c in chunks
    ):
        return "not_found"
    return "generate"


# ---------------------------------------------------------------------------
# Node: build_grounded_context
# ---------------------------------------------------------------------------
async def build_context_node(state: RAGState) -> RAGState:
    chunks = state.get("retrieved_chunks") or []
    context = build_context(chunks)
    sources = [
        {
            "document_id": str(c.document_id),
            "chunk_id": str(c.chunk_id),
            "filename": c.source_filename,
            "file_type": c.file_type,
            "page_number": c.page_number,
            "page_end": c.page_end,
            "section": c.chunk_metadata.get("section"),
            "chunk_index": c.chunk_index,
            "similarity": round(c.similarity, 4),
        }
        for c in chunks
    ]
    return {"context": context, "sources": sources}


# ---------------------------------------------------------------------------
# Node: generate_answer
# ---------------------------------------------------------------------------
LLMCallable = Callable[[str, str], Awaitable[str]]


def make_generate_node(llm: LLMCallable):
    async def node(state: RAGState) -> RAGState:
        try:
            answer = await llm(
                SYSTEM_PROMPT,
                build_user_prompt(state["question"], state["context"]),
            )
        except Exception as exc:  # noqa: BLE001
            logger.exception("LLM generation failed")
            raise ExternalServiceError(f"Answer generation failed: {exc}") from exc

        answer = (answer or "").strip()
        if not answer:
            answer = NOT_FOUND_MESSAGE
        return {"answer": answer}
    return node


# ---------------------------------------------------------------------------
# Node: validate_answer
# ---------------------------------------------------------------------------
async def validate_answer(state: RAGState) -> RAGState:
    """Final gate: normalize not-found response, set found flag."""
    answer = (state.get("answer") or "").strip()
    sources = state.get("sources") or []

    if answer == NOT_FOUND_MESSAGE or not sources:
        return {
            "answer": NOT_FOUND_MESSAGE,
            "found": False,
            "sources": [],
        }
    return {"found": True}


# ---------------------------------------------------------------------------
# Node: not_found (terminal for irrelevant retrieval)
# ---------------------------------------------------------------------------
async def not_found_node(state: RAGState) -> RAGState:
    return {
        "answer": NOT_FOUND_MESSAGE,
        "found": False,
        "sources": [],
    }