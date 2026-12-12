"""Loader unit tests — no network, no DB."""
from __future__ import annotations

import io

import pymupdf  # was: import fitz — avoids FutureWarning, matches PyMuPDF 1.24+
import pytest
from docx import Document as DocxDocument

from app.core.errors import CorruptedFileError, EmptyDocumentError
from app.rag.loaders.docx_loader import load_docx
from app.rag.loaders.pdf_loader import load_pdf
from app.rag.loaders.txt_loader import load_txt


# ---------------------------------------------------------------------------
# Helpers to synthesize test files
# ---------------------------------------------------------------------------
def make_pdf(pages: list[str]) -> bytes:
    """Build a real text PDF. Use Helvetica at 12pt — extractable across versions."""
    doc = pymupdf.open()
    for text in pages:
        page = doc.new_page(width=595, height=842)  # A4
        page.insert_text(
            (72, 100),
            text,
            fontsize=12,
            fontname="helv",
            color=(0, 0, 0),
        )
    buf = doc.tobytes()
    doc.close()
    return buf


def make_image_only_pdf() -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    page.draw_rect(pymupdf.Rect(50, 50, 200, 200), color=(0, 0, 0), fill=(0, 0, 0))
    buf = doc.tobytes()
    doc.close()
    return buf