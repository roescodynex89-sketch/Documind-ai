"""Chunker metadata preservation tests."""
from __future__ import annotations

from app.rag.chunker import chunk_document
from app.rag.loaders.base import ParsedDocument, ParsedPage


def test_chunk_preserves_page_number():
    parsed = ParsedDocument(
        pages=[
            ParsedPage(text="A" * 500, page_number=1),
            ParsedPage(text="B" * 500, page_number=2),
        ],
        file_type="pdf",
        total_pages=2,
    )
    chunks = chunk_document(parsed, source_filename="test.pdf")
    assert len(chunks) >= 1
    pages_seen = {c.page_number for c in chunks}
    assert pages_seen == {1, 2}
    for c in chunks:
        assert c.page_number == c.page_end


def test_chunk_no_page_straddle():
    """Long page 1 + long page 2 — chunks must not blend pages."""
    parsed = ParsedDocument(
        pages=[
            ParsedPage(text=("word " * 300), page_number=1),
            ParsedPage(text=("term " * 300), page_number=2),
        ],
        file_type="pdf",
        total_pages=2,
    )
    chunks = chunk_document(parsed, source_filename="mix.pdf")
    for c in chunks:
        if c.page_number == 1:
            assert "term term" not in c.content
        if c.page_number == 2:
            assert "word word" not in c.content


def test_chunk_index_monotonic():
    parsed = ParsedDocument(
        pages=[ParsedPage(text="X" * 3000, page_number=1)],
        file_type="txt",
        total_pages=1,
    )
    chunks = chunk_document(parsed, source_filename="big.txt")
    assert len(chunks) > 1
    assert [c.chunk_index for c in chunks] == list(range(len(chunks)))


def test_chunk_metadata_has_source_filename():
    parsed = ParsedDocument(
        pages=[ParsedPage(text="hello world", page_number=1)],
        file_type="txt",
        total_pages=1,
    )
    chunks = chunk_document(parsed, source_filename="doc.txt", document_id="abc")
    for c in chunks:
        assert c.chunk_metadata["source_filename"] == "doc.txt"
        assert c.chunk_metadata["file_type"] == "txt"
        assert c.chunk_metadata["document_id"] == "abc"


def test_chunk_docx_section_metadata():
    parsed = ParsedDocument(
        pages=[ParsedPage(text="Heading section body text", page_number=None, section="Intro")],
        file_type="docx",
        total_pages=1,
    )
    chunks = chunk_document(parsed, source_filename="doc.docx")
    assert chunks
    for c in chunks:
        assert c.page_number is None
        assert c.chunk_metadata.get("section") == "Intro"


def test_chunk_skips_empty_pages():
    parsed = ParsedDocument(
        pages=[
            ParsedPage(text="", page_number=1),
            ParsedPage(text="real content here", page_number=2),
            ParsedPage(text="   ", page_number=3),
        ],
        file_type="pdf",
        total_pages=3,
    )
    chunks = chunk_document(parsed, source_filename="sparse.pdf")
    assert len(chunks) >= 1
    assert all(c.page_number == 2 for c in chunks)