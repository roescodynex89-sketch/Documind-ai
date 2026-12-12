"""PDF loader using PyMuPDF.

Preserves 1-indexed page numbers. Detects scanned-image PDFs: if >=90% of
pages yield <20 chars, raises so ingestion marks the doc FAILED rather
than silently indexing empty content. OCR is NOT supported — documented.
"""
from __future__ import annotations

import logging

import pymupdf  # PyMuPDF (modern import path; `fitz` shim is deprecated)

from app.core.errors import CorruptedFileError, EmptyDocumentError
from app.rag.loaders.base import ParsedDocument, ParsedPage

logger = logging.getLogger(__name__)

_SCANNED_PAGE_CHAR_THRESHOLD = 20
_SCANNED_DOC_RATIO = 0.9


def load_pdf(data: bytes) -> ParsedDocument:
    """Extract text page-by-page from raw PDF bytes."""
    if not data:
        raise EmptyDocumentError("PDF file is empty.")

    try:
        doc = pymupdf.open(stream=data, filetype="pdf")
    except Exception as exc:  # noqa: BLE001
        raise CorruptedFileError(f"Could not open PDF: {exc}") from exc

    try:
        pages: list[ParsedPage] = []
        empty_pages = 0
        total = doc.page_count
        for idx in range(total):
            page = doc.load_page(idx)
            text = (page.get_text("text") or "").strip()
            if len(text) < _SCANNED_PAGE_CHAR_THRESHOLD:
                empty_pages += 1
            pages.append(ParsedPage(text=text, page_number=idx + 1))
    finally:
        doc.close()

    if total == 0:
        raise EmptyDocumentError("PDF has no pages.")
    if not any(p.text for p in pages):
        raise EmptyDocumentError(
            "PDF contains no extractable text — likely a scanned/image-only PDF. "
            "OCR is not supported in this deployment."
        )
    if empty_pages / total >= _SCANNED_DOC_RATIO:
        raise EmptyDocumentError(
            f"{empty_pages}/{total} pages have no extractable text — "
            "likely a scanned PDF. OCR is not supported."
        )

    return ParsedDocument(pages=pages, file_type="pdf", total_pages=total)