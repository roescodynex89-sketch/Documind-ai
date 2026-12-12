"""Storage abstraction for uploaded originals.

Interface allows swapping LocalStorage (dev / HF Spaces w/ persistent volume)
for S3/GCS later without touching services.
"""
from __future__ import annotations

import shutil
from abc import ABC, abstractmethod
from pathlib import Path

from app.core.config import settings
from app.utils.files import safe_join_under


class StorageBackend(ABC):
    """Persistent storage for uploaded document originals."""

    @abstractmethod
    def save(self, key: str, data: bytes) -> str:
        """Persist `data` under `key`. Returns the storage reference string."""

    @abstractmethod
    def delete(self, key: str) -> None:
        """Remove stored object. No-op if absent."""

    @abstractmethod
    def exists(self, key: str) -> bool: ...

    @abstractmethod
    def path(self, key: str) -> Path | None:
        """Local path if backend is filesystem-based; else None."""


class LocalStorage(StorageBackend):
    """Filesystem storage rooted at UPLOAD_DIR.

    WARNING: Hugging Face Spaces free tier has ephemeral FS — originals reset
    on container restart. Embeddings in Neon survive. See README.
    """

    def __init__(self, root: str | Path | None = None):
        self.root = Path(root or settings.UPLOAD_DIR).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, key: str, data: bytes) -> str:
        target = safe_join_under(self.root, key)
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(target)  # atomic
        return str(target)

    def delete(self, key: str) -> None:
        try:
            target = safe_join_under(self.root, key)
        except Exception:
            return
        if target.is_file():
            target.unlink(missing_ok=True)

    def exists(self, key: str) -> bool:
        try:
            return safe_join_under(self.root, key).is_file()
        except Exception:
            return False

    def path(self, key: str) -> Path | None:
        try:
            return safe_join_under(self.root, key)
        except Exception:
            return None


def get_storage() -> StorageBackend:
    """Factory — returns configured backend. Extend for S3."""
    return LocalStorage()