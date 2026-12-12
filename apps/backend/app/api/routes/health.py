"""Health endpoint — liveness + DB reachability check."""
from __future__ import annotations

import logging

from fastapi import APIRouter, status
from sqlalchemy import text

from app.core.config import settings
from app.db.session import engine
from app.schemas.common import HealthResponse

logger = logging.getLogger(__name__)
router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Liveness + DB status",
)
async def health() -> HealthResponse:
    """Always 200 if the process is alive. `database` field reports DB state."""
    db_status = "unavailable"
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception as exc:  # noqa: BLE001
        logger.warning("DB health check failed: %s", exc)

    return HealthResponse(
        status="ok",
        version=settings.APP_VERSION,
        environment=settings.APP_ENV,
        database=db_status,
    )