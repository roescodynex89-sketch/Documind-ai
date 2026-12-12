"""Shared dataclasses for loaders.

Design:
  ParsedDocument = ordered list of ParsedPage
  ParsedPage carries text + page number (None for formats without pages).
  Loaders are pure: no DB, no storage, no embeddings.

DOCX has no page concept: page_number will be None. Citations render
`filename.docx, section: "Heading"` instead of `p. N`. Documented per spec.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class ParsedPage:
    text: str
    page_number: int | None = None  # None for page-less formats (DOCX)
    section: str | None = None       # e.g. DOCX heading
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class ParsedDocument:
    pages: list[ParsedPage]
    file_type: str          # "pdf" | "docx" | "txt"
    total_pages: int        # count of logical pages; DOCX = 1 (whole doc)

    def has_text(self) -> bool:
        return any(p.text.strip() for p in self.pages)

    def full_text(self) -> str:
        return "\n\n".join(p.text for p in self.pages if p.text.strip())