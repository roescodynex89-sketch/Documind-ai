"""Plain-text loader with safe encoding detection.

Tries UTF-8 → UTF-16 → charset-normalizer guess → cp1252 fallback.
Rejects clearly binary content.
"""
from __future__ import annotations

import logging

from charset_normalizer import from_bytes

from app.core.errors import CorruptedFileError, EmptyDocumentError
from app.rag.loaders.base import ParsedDocument, ParsedPage

logger = logging.getLogger(__name__)


def _decode(data: bytes) -> str:
    # 1. UTF-8 (strict)
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        pass
    # 2. UTF-16 (BOM-aware)
    for enc in ("utf-16", "utf-16-le", "utf-16-be"):
        try:
            text = data.decode(enc)
            if "\x00" not in text:
                return text
        except UnicodeDecodeError:
            continue
    # 3. charset-normalizer
    guess = from_bytes(data).best()
    if guess is not None:
        return str(guess)
    # 4. Last resort
    try:
        return data.decode("cp1252")
    except UnicodeDecodeError as exc:
        raise CorruptedFileError(
            "Could not decode TXT file with any supported encoding."
        ) from exc


def load_txt(data: bytes) -> ParsedDocument:
    """Extract text; treat whole file as one logical page."""
    if not data or not data.strip():
        raise EmptyDocumentError("TXT file is empty.")

    text = _decode(data)
    if not text.strip():
        raise EmptyDocumentError("TXT file contains only whitespace.")

    page = ParsedPage(text=text, page_number=1)
    return ParsedDocument(pages=[page], file_type="txt", total_pages=1)