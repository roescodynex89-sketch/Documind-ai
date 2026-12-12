"""DOCX loader using python-docx.

Extracts:
  - Paragraph text in document order
  - Table cells (row-major, joined by " | ")
  - Section context: the most recent Heading 1-6 before each paragraph

DOCX has NO page concept — page_number is None. Citations render as
`filename.docx, section: "Heading"`. Documented per spec Section 5.
"""
from __future__ import annotations

import io
import logging

from docx import Document as DocxDocument
from docx.table import Table
from docx.text.paragraph import Paragraph

from app.core.errors import CorruptedFileError, EmptyDocumentError
from app.rag.loaders.base import ParsedDocument, ParsedPage

logger = logging.getLogger(__name__)

_HEADING_PREFIXES = ("Heading ", "Title", "Subtitle")


def _is_heading(paragraph: Paragraph) -> bool:
    style = (paragraph.style.name if paragraph.style else "") or ""
    return style.startswith(_HEADING_PREFIXES) or style in {"Title", "Subtitle"}


def _iter_block_items(parent):
    """Yield Paragraphs and Tables in document order."""
    from docx.oxml.ns import qn

    body = parent.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, parent)
        elif child.tag == qn("w:tbl"):
            yield Table(child, parent)


def _table_to_text(table: Table) -> str:
    rows = []
    for row in table.rows:
        cells = [c.text.strip().replace("\n", " ") for c in row.cells]
        if any(cells):
            rows.append(" | ".join(cells))
    return "\n".join(rows)


def load_docx(data: bytes) -> ParsedDocument:
    """Extract text + sections from a DOCX file."""
    if not data:
        raise EmptyDocumentError("DOCX file is empty.")

    try:
        doc = DocxDocument(io.BytesIO(data))
    except Exception as exc:  # noqa: BLE001
        raise CorruptedFileError(f"Could not open DOCX: {exc}") from exc

    blocks: list[str] = []
    current_section: str | None = None
    page = ParsedPage(text="", page_number=None, section=None)

    for block in _iter_block_items(doc):
        if isinstance(block, Paragraph):
            text = block.text.strip()
            if not text:
                continue
            if _is_heading(block):
                # Flush current page buffer before starting a new section
                if page.text.strip():
                    blocks.append(page.text.strip())
                current_section = text
                page = ParsedPage(text="", page_number=None, section=current_section)
                # Heading itself becomes first line of section
                page.text = f"{text}\n"
            else:
                page.section = current_section
                page.text += text + "\n"
        elif isinstance(block, Table):
            table_text = _table_to_text(block)
            if table_text:
                page.text += f"\n[TABLE]\n{table_text}\n[/TABLE]\n"

    if page.text.strip():
        blocks.append(page.text.strip())

    if not blocks:
        raise EmptyDocumentError("DOCX contains no extractable text.")

    # Single logical "page" carrying entire document text, plus section metadata
    combined = "\n\n".join(blocks)
    final_page = ParsedPage(
        text=combined,
        page_number=None,
        section=None,
    )
    return ParsedDocument(pages=[final_page], file_type="docx", total_pages=1)