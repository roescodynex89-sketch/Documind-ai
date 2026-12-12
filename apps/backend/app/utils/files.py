"""File validation, sanitization, MIME detection.

Security-relevant: filenames are treated as untrusted input. We strip path
components, reject traversal, and enforce extension whitelist. MIME is
sniffed from *content*, not the client-provided Content-Type.
"""
from __future__ import annotations

import logging
import re
from pathlib import Path

from app.core.errors import (
    CorruptedFileError,
    EmptyDocumentError,
    FileTooLargeError,
    UnsupportedFileError,
)

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS: dict[str, str] = {
    ".pdf": "application/pdf",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".txt": "text/plain",
}

# Magic byte prefixes for content verification
_MAGIC: dict[str, tuple[bytes, ...]] = {
    ".pdf": (b"%PDF-",),
    ".docx": (b"PK\x03\x04",),  # DOCX is a ZIP
    # TXT has no magic — validated differently
}

_SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


def sanitize_filename(name: str) -> str:
    """Strip path components, collapse unsafe chars, enforce a safe basename.

    Prevents path traversal (`../`, absolute paths) and header injection.
    """
    if not name or not name.strip():
        raise UnsupportedFileError("Filename is empty.")

    # Take only the basename — kills ../ and absolute paths
    base = Path(name).name
    if base in {".", ".."} or not base:
        raise UnsupportedFileError("Invalid filename.")

    # Collapse whitespace/unsafe chars, cap length
    base = base.strip().replace("\x00", "")
    base = _SAFE_NAME_RE.sub("_", base)
    base = base.lstrip(".")  # no hidden files
    if not base:
        raise UnsupportedFileError("Filename contains no safe characters.")

    # Preserve extension, cap stem at 200 chars
    stem, dot, ext = base.rpartition(".")
    if not dot:
        raise UnsupportedFileError(f"Filename has no extension: {name!r}")
    stem = stem[:200] or "file"
    return f"{stem}.{ext.lower()}"


def detect_extension(filename: str) -> str:
    """Return lowercased extension including dot, or raise."""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise UnsupportedFileError(
            f"Unsupported extension {ext!r}. Allowed: {sorted(ALLOWED_EXTENSIONS)}"
        )
    return ext


def sniff_mime(filename: str, content: bytes) -> str:
    """Determine MIME from content; trust extension only as tiebreak.

    Uses python-magic if available; otherwise falls back to magic bytes.
    Client-provided Content-Type is ignored (attacker controlled).
    """
    ext = detect_extension(filename)

    if not content or not content.strip():
        raise EmptyDocumentError("Uploaded file is empty.")

    # Try libmagic first
    try:
        import magic  # type: ignore

        detected = magic.from_buffer(content[:4096], mime=True)
        if detected:
            return _verify_matches_extension(detected, ext)
    except ImportError:
        logger.debug("python-magic/libmagic unavailable; using byte-signature fallback")
    except Exception as exc:  # noqa: BLE001
        logger.warning("libmagic sniff failed (%s); using fallback", exc)

    # Fallback: magic-byte check
    return _fallback_sniff(ext, content)


def _verify_matches_extension(detected: str, ext: str) -> str:
    """Guard: if libmagic and extension disagree on non-text, raise."""
    expected = ALLOWED_EXTENSIONS[ext]
    # PDF and DOCX must match exactly. TXT is permissive.
    if ext == ".txt":
        return detected  # anything text-ish is fine
    if detected != expected and not (
        ext == ".docx" and detected in {"application/zip", "application/octet-stream"}
    ):
        raise UnsupportedFileError(
            f"Content does not match extension {ext}: detected {detected}"
        )
    return expected


def _fallback_sniff(ext: str, content: bytes) -> str:
    """Fallback when libmagic missing. TXT validated as printable text."""
    if ext == ".txt":
        # Accept UTF-8, UTF-16, ASCII. Reject binary (>30% non-printable).
        non_printable = sum(
            1 for b in content[:2048]
            if b < 9 or (13 < b < 32) or b == 0x7F
        )
        if non_printable > len(content[:2048]) * 0.3:
            raise UnsupportedFileError("TXT file appears to contain binary data.")
        return "text/plain"

    prefixes = _MAGIC.get(ext)
    if prefixes and not any(content.startswith(p) for p in prefixes):
        raise CorruptedFileError(
            f"File content does not match expected {ext} format. "
            f"Expected magic bytes: {prefixes[0]!r}"
        )
    return ALLOWED_EXTENSIONS[ext]


def validate_file_size(size: int, max_bytes: int) -> None:
    if size <= 0:
        raise EmptyDocumentError("Uploaded file is empty.")
    if size > max_bytes:
        raise FileTooLargeError(
            f"File is {size} bytes; max allowed is {max_bytes} bytes."
        )


def safe_join_under(root: Path, relative: str) -> Path:
    """Join `relative` under `root`, refusing escapes.

    Defensive even after sanitize_filename — a second wall.
    """
    root = root.resolve()
    candidate = (root / relative).resolve()
    if root not in candidate.parents and candidate != root:
        raise UnsupportedFileError("Path traversal detected.")
    return candidate