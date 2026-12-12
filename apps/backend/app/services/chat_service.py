"""Chat orchestration — invoke RAG graph, persist messages."""
from __future__ import annotations

import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import NotFoundError
from app.graphs.rag_graph import build_rag_graph
from app.models.conversation import Conversation
from app.models.enums import MessageRole
from app.models.message import Message
from app.rag.embedding_service import EmbeddingService
from app.rag.retriever import Retriever
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.message_repo import MessageRepository
from app.services.gemini_llm import GeminiLLM

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(
        self,
        db: AsyncSession,
        *,
        embedder: EmbeddingService | None = None,
        retriever: Retriever | None = None,
        llm=None,
    ) -> None:
        self.db = db
        self.embedder = embedder or EmbeddingService()
        self.retriever = retriever or Retriever()
        self.llm = llm or GeminiLLM()
        self.conv_repo = ConversationRepository(db)
        self.msg_repo = MessageRepository(db)

    async def ask(
        self,
        *,
        question: str,
        session_id: str,
        conversation_id: uuid.UUID | None = None,
        document_ids: list[uuid.UUID] | None = None,
    ) -> dict:
        # Resolve or create conversation
        if conversation_id is not None:
            conv = await self.conv_repo.get_for_session(conversation_id, session_id)
            if conv is None:
                raise NotFoundError("Conversation not found for this session.")
        else:
            conv = Conversation(
                session_id=session_id,
                title=question[:80] or "New chat",
            )
            await self.conv_repo.create(conv)

        # Persist the user message immediately
        await self.msg_repo.create(
            Message(
                conversation_id=conv.id,
                role=MessageRole.USER,
                content=question,
                sources=[],
            )
        )

        # Build fresh graph per request with this db session
        graph = build_rag_graph(
            embedder=self.embedder,
            retriever=self.retriever,
            llm=self.llm,
            db=self.db,
        )

        result = await graph.ainvoke(
            {
                "question": question,
                "conversation_id": conv.id,
                "document_ids": document_ids,
                "session_id": session_id,
            }
        )

        answer = result.get("answer") or "Not found in the provided documents."
        found = bool(result.get("found"))
        sources = result.get("sources") or []

        # Persist assistant message
        await self.msg_repo.create(
            Message(
                conversation_id=conv.id,
                role=MessageRole.ASSISTANT,
                content=answer,
                sources=sources,
            )
        )

        return {
            "conversation_id": conv.id,
            "answer": answer,
            "found": found,
            "sources": sources,
            "retrieval": {
                "top_k": settings.RETRIEVAL_TOP_K,
                "threshold": settings.RETRIEVAL_SCORE_THRESHOLD,
                "chunks_returned": len(sources),
            },
        }