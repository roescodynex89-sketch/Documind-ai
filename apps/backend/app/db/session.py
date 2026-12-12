# """Async DB engine and session factory."""
# from __future__ import annotations

# from collections.abc import AsyncIterator

# from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# from app.core.config import settings

# engine = create_async_engine(
#     settings.DATABASE_URL,
#     echo=False,
#     pool_pre_ping=True,
#     pool_size=5,
#     max_overflow=10,
# )

# AsyncSessionLocal = async_sessionmaker(
#     bind=engine,
#     class_=AsyncSession,
#     expire_on_commit=False,
#     autoflush=False,
# )


# async def get_db() -> AsyncIterator[AsyncSession]:
#     """FastAPI dependency yielding an async DB session."""
#     async with AsyncSessionLocal() as session:
#         try:
#             yield session
#         except Exception:
#             await session.rollback()
#             raise




"""Async DB engine and session factory."""
from __future__ import annotations

from collections.abc import AsyncIterator
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings


def normalize_async_url(url: str) -> str:
    """Convert libpq-style sslmode to asyncpg ssl and strip channel_binding."""
    if "sslmode=" not in url and "channel_binding=" not in url:
        return url
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    params.pop("channel_binding", None)
    if "sslmode" in params:
        params["ssl"] = params.pop("sslmode")
    new_query = urlencode(params, doseq=True)
    return urlunparse(parsed._replace(query=new_query))


engine = create_async_engine(
    normalize_async_url(settings.DATABASE_URL),
    echo=False,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncIterator[AsyncSession]:
    """FastAPI dependency yielding an async DB session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise

