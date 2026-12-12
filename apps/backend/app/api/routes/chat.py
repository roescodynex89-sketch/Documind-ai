"""Chat + conversation routes."""
from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CsrfOK, SessionId, enforce_chat_rate
from app.core.errors import NotFoundError
from app.db.session import get_db
from app.repositories.conversation_repo import ConversationRepository
from app.repositories.message_repo import MessageRepository
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ConversationDetailResponse,
    ConversationListResponse,
    ConversationResponse,
    MessageResponse,
)
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post(
    "",
    response_model=ChatResponse,
    dependencies=[Depends(enforce_chat_rate)],
    summary="Ask a question (RAG over visible docs)",
)
async def chat(
    body: ChatRequest,
    session_id: SessionId,
    _csrf: CsrfOK,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ChatResponse:
    svc = ChatService(db)
    result = await svc.ask(
        question=body.question,
        session_id=session_id,
        conversation_id=body.conversation_id,
        document_ids=body.document_ids,
    )
    await db.commit()
    return ChatResponse(**result)


@router.get(
    "/conversations",
    response_model=ConversationListResponse,
    summary="List this session's conversations",
)
async def list_conversations(
    session_id: SessionId,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ConversationListResponse:
    repo = ConversationRepository(db)
    convs = await repo.list_for_session(session_id)
    return ConversationListResponse(
        conversations=[ConversationResponse.model_validate(c) for c in convs],
        total=len(convs),
    )


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationDetailResponse,
    summary="Get a conversation + its messages",
)
async def get_conversation(
    conversation_id: uuid.UUID,
    session_id: SessionId,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ConversationDetailResponse:
    conv_repo = ConversationRepository(db)
    msg_repo = MessageRepository(db)
    conv = await conv_repo.get_for_session(conversation_id, session_id)
    if conv is None:
        raise NotFoundError("Conversation not found.")
    msgs = await msg_repo.list_by_conversation(conv.id)
    return ConversationDetailResponse(
        **ConversationResponse.model_validate(conv).model_dump(),
        messages=[
            MessageResponse(
                id=m.id,
                role=m.role.value,
                content=m.content,
                sources=m.sources or [],
                created_at=m.created_at,
            )
            for m in msgs
        ],
    )


@router.delete(
    "/conversations/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete one of this session's conversations",
)
async def delete_conversation(
    conversation_id: uuid.UUID,
    session_id: SessionId,
    _csrf: CsrfOK,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    repo = ConversationRepository(db)
    conv = await repo.get_for_session(conversation_id, session_id)
    if conv is None:
        raise NotFoundError("Conversation not found.")
    await repo.delete(conv)
    await db.commit()