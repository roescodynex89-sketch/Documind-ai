"""Chunking using LangChain's RecursiveCharacterTextSplitter.

Guarantees metadata propagation:
  - document_id (added later in service, but preserved if passed)
  - page_number / page_end (per chunk; DOCX = None)
  - chunk_index (monotonic across whole doc)
  - source_filename
  - section (DOCX heading, if any)
  - file_type

Page-range logic: when a chunk falls within a single ParsedPage, page_number
== page_end. We chunk *per page* so boundaries never straddle pages — that's
how "Preserve original page number" is guaranteed. TXT and DOCX are single-
page, so one split pass.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings
from app.rag.loaders.base import ParsedDocument

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class Chunk:
    content: str
    chunk_index: int
    page_number: int | None
    page_end: int | None
    chunk_metadata: dict[str, Any] = field(default_factory=dict)


def _splitter() -> RecursiveCharacterTextSplitter:
    return RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
        keep_separator=True,
    )


def chunk_document(
    parsed: ParsedDocument,
    *,
    source_filename: str,
    document_id: str | None = None,
) -> list[Chunk]:
    """Split a ParsedDocument into Chunks with page-level metadata.

    Iterates page-by-page so no chunk straddles pages — preserves citations.
    DOCX/TXT have a single ParsedPage; output is still one pass.
    """
    splitter = _splitter()
    chunks: list[Chunk] = []
    global_idx = 0

    for page in parsed.pages:
        if not page.text.strip():
            continue
        pieces = splitter.split_text(page.text)
        for piece in pieces:
            if not piece.strip():
                continue
            meta: dict[str, Any] = {
                "source_filename": source_filename,
                "file_type": parsed.file_type,
            }
            if page.section:
                meta["section"] = page.section
            if document_id:
                meta["document_id"] = document_id

            chunks.append(
                Chunk(
                    content=piece,
                    chunk_index=global_idx,
                    page_number=page.page_number,
                    page_end=page.page_number,
                    chunk_metadata=meta,
                )
            )
            global_idx += 1

    if not chunks:
        logger.warning("Chunking produced no chunks for %s", source_filename)

    return chunks