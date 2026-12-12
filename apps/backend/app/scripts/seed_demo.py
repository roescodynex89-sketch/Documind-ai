"""Idempotent demo seed.

Usage:
    python -m app.scripts.seed_demo

Behavior:
  - For each seed_data/*.txt:
      * If a DEMO document with that filename exists AND has chunks -> skip.
      * If it exists but has 0 chunks -> delete and re-ingest (repair).
      * If not present -> ingest through DocumentService (same pipeline
        as visitor uploads).
  - Reports per-file status.
  - Exit code 0 on full success, 1 on any failure.

Safe to run on every deploy. Never deletes demo docs on its own.
"""
from __future__ import annotations

import asyncio
import logging
import sys
from pathlib import Path

from sqlalchemy import select

from app.core.logging import configure_logging
from app.db.session import AsyncSessionLocal, engine
from app.models.document import Document
from app.models.enums import DocumentStatus, DocumentType
from app.repositories.chunk_repo import ChunkRepository
from app.repositories.document_repo import DocumentRepository
from app.services.document_service import DocumentService

logger = logging.getLogger(__name__)

SEED_DIR = Path(__file__).resolve().parents[2] / "seed_data"
SEED_FILES = ["technical_docs.txt", "rag_docs.txt", "business_docs.txt"]


async def _seed_one(db, filename: str) -> str:
    path = SEED_DIR / filename
    if not path.exists():
        return f"MISSING  {filename} (expected at {path})"

    data = path.read_bytes()
    doc_repo = DocumentRepository(db)
    chunk_repo = ChunkRepository(db)

    existing = await doc_repo.demo_document_by_filename(filename)

    if existing is not None:
        chunks = await chunk_repo.list_by_document(existing.id)
        if existing.status == DocumentStatus.COMPLETED and chunks:
            return f"SKIP     {filename} (already ingested, {len(chunks)} chunks)"
        # Repair path: prior failure or empty — wipe and redo
        logger.info("Repairing seed %s (status=%s, chunks=%d)",
                    filename, existing.status, len(chunks))
        svc = DocumentService(db)
        await svc.delete_document(existing)
        await db.flush()

    svc = DocumentService(db)
    try:
        doc = await svc.ingest_demo(filename=filename, data=data)
        return f"OK       {filename} ({doc.total_chunks} chunks, {doc.total_pages} pages)"
    except Exception as exc:  # noqa: BLE001
        return f"FAILED   {filename}: {exc}"


async def main() -> int:
    configure_logging()
    results: list[str] = []
    async with AsyncSessionLocal() as db:
        for filename in SEED_FILES:
            try:
                msg = await _seed_one(db, filename)
                await db.commit()
            except Exception as exc:  # noqa: BLE001
                await db.rollback()
                msg = f"FAILED   {filename}: {exc}"
            results.append(msg)
            print(msg)

    await engine.dispose()
    failed = any(r.startswith("FAILED") for r in results)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))