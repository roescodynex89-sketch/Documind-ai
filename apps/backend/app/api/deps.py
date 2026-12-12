"""FastAPI dependencies: session identity + CSRF gate + rate limits.

Two session flavors:

  require_session  — MUST have a valid signed cookie; 401 otherwise.
                     Use for reads that reference visitor-private data.

  optional_session — returns session_id or None.
                     Use for endpoints that create a session on demand.

CSRF gate:
  require_csrf  — validates X-CSRF-Token against the double-submit cookie.
                  Chain it after require_session on all state-changing routes.
"""
from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Request

from app.core.config import settings
from app.core.errors import ForbiddenError
from app.core.security import CSRF_HEADER_NAME, verify_csrf
from app.services.rate_limit import chat_limiter, upload_limiter
from app.services.session_service import read_csrf_cookie, read_session_id


async def optional_session(request: Request) -> str | None:
    return read_session_id(request)


async def require_session(
    session_id: Annotated[str | None, Depends(optional_session)],
) -> str:
    if not session_id:
        # 401-ish but no WWW-Authenticate (no auth scheme)
        raise ForbiddenError("No active session. Call POST /api/v1/session/init first.")
    return session_id


async def require_csrf(request: Request) -> None:
    """Double-submit CSRF check. Depends only on request, run alongside session."""
    cookie_token = read_csrf_cookie(request)
    header_token = request.headers.get(CSRF_HEADER_NAME)
    verify_csrf(cookie_token, header_token)


# Convenience aliases for route signatures
SessionId = Annotated[str, Depends(require_session)]
OptionalSessionId = Annotated[str | None, Depends(optional_session)]
CsrfOK = Annotated[None, Depends(require_csrf)]


# Rate-limit dependencies
_chat_limiter = chat_limiter(settings.RATE_LIMIT_CHAT)
_upload_limiter = upload_limiter(settings.RATE_LIMIT_UPLOAD)


async def enforce_chat_rate(
    session_id: Annotated[str, Depends(require_session)],
) -> None:
    _chat_limiter.check(session_id)


async def enforce_upload_rate(
    session_id: Annotated[str, Depends(require_session)],
) -> None:
    _upload_limiter.check(session_id)