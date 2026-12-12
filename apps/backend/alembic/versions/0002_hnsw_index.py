"""HNSW cosine index on document_chunks.embedding.

Separate migration so index build can use a longer statement timeout on Neon.

Revision ID: 0002
Revises: 0001
Create Date: 2026-01-15
"""
from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "0002"
down_revision: str | Sequence[str] | None = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Allow slow HNSW build to finish on Neon free tier
    op.execute("SET statement_timeout = '5min';")
    op.execute(
        "CREATE INDEX ix_chunks_embedding_hnsw "
        "ON document_chunks "
        "USING hnsw (embedding vector_cosine_ops) "
        "WITH (m = 16, ef_construction = 64);"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_chunks_embedding_hnsw;")