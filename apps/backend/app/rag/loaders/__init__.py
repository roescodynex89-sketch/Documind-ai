"""Document loaders. Each parses one file type into ParsedDocument."""
from app.rag.loaders.base import ParsedDocument, ParsedPage
from app.rag.loaders.docx_loader import load_docx
from app.rag.loaders.pdf_loader import load_pdf
from app.rag.loaders.txt_loader import load_txt

__all__ = ["ParsedDocument", "ParsedPage", "load_pdf", "load_docx", "load_txt"]