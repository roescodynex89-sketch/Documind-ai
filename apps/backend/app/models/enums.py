"""Enumerations shared across models."""
from __future__ import annotations

import enum


class DocumentType(str, enum.Enum):
    DEMO = "DEMO"
    UPLOAD = "UPLOAD"


class DocumentStatus(str, enum.Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class MessageRole(str, enum.Enum):
    USER = "user"
    ASSISTANT = "assistant"