"""Application settings loaded from environment variables.

Single source of truth for configuration. All other modules must import
`settings` from here — never read os.environ directly.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application configuration."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Database ---
    DATABASE_URL: str = Field(
        ...,
        description="Async SQLAlchemy URL (postgresql+asyncpg://...)",
    )
    DATABASE_URL_SYNC: str | None = Field(
        default=None,
        description="Sync URL for Alembic. Derived from DATABASE_URL if unset.",
    )

    # --- Gemini ---
    GEMINI_API_KEY: str = Field(..., min_length=10)
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"
    GEMINI_EMBEDDING_DIMENSION: int = Field(default=1536, ge=128, le=3072)
    GEMINI_CHAT_MODEL: str = "gemini-2.0-flash"

    # --- App ---
    APP_ENV: Literal["development", "production", "test"] = "development"
    APP_NAME: str = "DocuMind AI"
    APP_VERSION: str = "0.1.0"

    # --- CORS ---
    FRONTEND_URL: str = "http://localhost:3000"
    ALLOWED_ORIGINS: str = "http://localhost:3000"

    # --- Session ---
    SESSION_SECRET: str = Field(..., min_length=32)
    SESSION_COOKIE_NAME: str = "documind_session"
    SESSION_TTL_SECONDS: int = 604_800  # 7 days

    # --- Uploads ---
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = Field(default=20, ge=1, le=100)

    # --- Chunking ---
    CHUNK_SIZE: int = Field(default=1000, ge=100)
    CHUNK_OVERLAP: int = Field(default=150, ge=0)

    # --- Retrieval ---
    RETRIEVAL_TOP_K: int = Field(default=5, ge=1, le=50)
    RETRIEVAL_SCORE_THRESHOLD: float = Field(default=0.55, ge=0.0, le=1.0)

    # --- Rate limits (per session, per minute) ---
    RATE_LIMIT_CHAT: int = 20
    RATE_LIMIT_UPLOAD: int = 5

    # --- Cookies ---
    COOKIE_SECURE: bool = False
    COOKIE_SAMESITE: Literal["lax", "strict", "none"] = "lax"

    # ------------------------------------------------------------------
    # Validators
    # ------------------------------------------------------------------
    @field_validator("CHUNK_OVERLAP")
    @classmethod
    def _overlap_lt_size(cls, v: int, info) -> int:
        size = info.data.get("CHUNK_SIZE", 1000)
        if v >= size:
            raise ValueError("CHUNK_OVERLAP must be less than CHUNK_SIZE")
        return v

    @field_validator("COOKIE_SAMESITE")
    @classmethod
    def _none_requires_secure(cls, v: str, info) -> str:
        if v == "none" and not info.data.get("COOKIE_SECURE", False):
            raise ValueError(
                "COOKIE_SAMESITE=none requires COOKIE_SECURE=true (browser rule)"
            )
        return v

    # ------------------------------------------------------------------
    # Derived properties
    # ------------------------------------------------------------------
    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def sync_database_url(self) -> str:
        if self.DATABASE_URL_SYNC:
            return self.DATABASE_URL_SYNC
        return self.DATABASE_URL.replace("+asyncpg", "+psycopg2")


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance. Call from any module."""
    return Settings()


settings = get_settings()