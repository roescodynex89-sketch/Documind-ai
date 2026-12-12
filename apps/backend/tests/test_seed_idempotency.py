"""Verify seed_demo is safe to run twice."""
from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_seed_idempotency(db_url, monkeypatch):
    # Stub embedder
    from app.rag import embedding_service as es

    async def fake_embed(self, texts):
        return [[0.01] * 1536 for _ in texts]

    monkeypatch.setattr(es.EmbeddingService, "embed_documents", fake_embed)

    from app.scripts import seed_demo

    rc1 = await seed_demo.main()
    rc2 = await seed_demo.main()
    assert rc1 == 0
    assert rc2 == 0