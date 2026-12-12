"""Session bootstrap endpoint.

Frontend calls POST /api/v1/session/init once on load. Response ensures
both cookies exist. Idempotent — repeat calls return the *existing* session.
"""
from __future__ import annotations

from fastapi import APIRouter, Request, Response, status
from pydantic import BaseModel

from app.services.session_service import ensure_session

router = APIRouter(prefix="/session", tags=["session"])


class SessionInitResponse(BaseModel):
    session_id: str
    created: bool
    message: str


@router.post(
    "/init",
    response_model=SessionInitResponse,
    status_code=status.HTTP_200_OK,
    summary="Ensure anonymous session cookie exists",
)
async def init_session(
    request: Request,
    response: Response,
) -> SessionInitResponse:
    """Issue session + CSRF cookies if missing; otherwise reuse.

    Safe to call repeatedly. No CSRF check here (bootstrap is exempt:
    no visitor-owned data can be mutated by obtaining a session).
    """
    session_id, created = ensure_session(request, response)
    return SessionInitResponse(
        session_id=session_id,
        created=created,
        message="Session created." if created else "Session already active.",
    )