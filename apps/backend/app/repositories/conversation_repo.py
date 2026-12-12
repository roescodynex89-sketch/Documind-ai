"""Conversation CRUD."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import Conversation


class ConversationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, conv: Conversation) -> Conversation:
        self.db.add(conv)
        await self.db.flush()
        return conv

    async def get_for_session(
        self, conv_id: uuid.UUID, session_id: str
    ) -> Conversation | None:
        stmt = (
            select(Conversation)
            .where(Conversation.id == conv_id)
            .where(Conversation.session_id == session_id)
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def list_for_session(self, session_id: str) -> list[Conversation]:
        stmt = (
            select(Conversation)
            .where(Conversation.session_id == session_id)
            .order_by(Conversation.updated_at.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def delete(self, conv: Conversation) -> None:
        await self.db.delete(conv)
        await self.db.flush()