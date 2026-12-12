"""One-time DB bootstrap: ensure pgvector extension exists.

Table creation is handled by Alembic — this only runs the extension DDL
so migrations can use `vector` type.
"""
from __future__ import annotations

import logging

from sqlalchemy import text

from app.db.session import engine

logger = logging.getLogger(__name__)


async def ensure_pgvector_extension() -> None:
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
    logger.info("pgvector extension ensured.")