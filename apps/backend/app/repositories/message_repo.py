"""Message CRUD."""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.message import Message


class MessageRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, msg: Message) -> Message:
        self.db.add(msg)
        await self.db.flush()
        return msg

    async def list_by_conversation(self, conv_id: uuid.UUID) -> list[Message]:
        stmt = (
            select(Message)
            .where(Message.conversation_id == conv_id)
            .order_by(Message.created_at)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())