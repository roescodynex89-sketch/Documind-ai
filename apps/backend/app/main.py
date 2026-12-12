"""FastAPI application entrypoint."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, session
from app.core.config import settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.db.init_db import ensure_pgvector_extension
from app.api.routes import chat, demo, documents, health, session, sources
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    logger.info(
        "Starting %s v%s (%s)",
        settings.APP_NAME, settings.APP_VERSION, settings.APP_ENV,
    )
    try:
        await ensure_pgvector_extension()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Could not ensure pgvector extension at startup: %s", exc)
    yield
    logger.info("Shutting down %s", settings.APP_NAME)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["*"],
    )

    register_exception_handlers(app)

    app.include_router(health.router, prefix="/api/v1")
    app.include_router(session.router, prefix="/api/v1")
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(session.router, prefix="/api/v1")
    app.include_router(documents.router, prefix="/api/v1")
    app.include_router(chat.router, prefix="/api/v1")
    app.include_router(sources.router, prefix="/api/v1")
    app.include_router(demo.router, prefix="/api/v1")
    return app


app = create_app()