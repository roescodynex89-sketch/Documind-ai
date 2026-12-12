"""Session service — thin wrapper over core.security.

Kept separate so future features (session rotation, revocation list)
can slot in without touching the security primitives.
"""
from __future__ import annotations

from fastapi import Request, Response

from app.core.security import (
    CSRF_COOKIE_NAME,
    generate_csrf_token,
    generate_session_token,
    set_session_cookies,
    sign_session_token,
    verify_session_cookie,
)
from app.core.config import settings


def read_session_id(request: Request) -> str | None:
    """Extract raw session ID from the signed cookie, or None."""
    signed = request.cookies.get(settings.SESSION_COOKIE_NAME)
    if not signed:
        return None
    return verify_session_cookie(signed)


def issue_new_session(request: Request, response: Response) -> tuple[str, str]:
    """Create a fresh session cookie + CSRF token on the response.

    Returns (session_id, csrf_token). Caller usually only needs the ID.
    """
    session_id = generate_session_token()
    csrf = generate_csrf_token()
    signed = sign_session_token(session_id)
    set_session_cookies(response, signed_session=signed, csrf_token=csrf)
    return session_id, csrf


def ensure_session(request: Request, response: Response) -> tuple[str, bool]:
    """Return (session_id, created). Creates cookie if absent/invalid.

    Use for endpoints that can safely be called anonymously and don't
    mutate visitor-owned data.
    """
    existing = read_session_id(request)
    if existing:
        return existing, False
    sid, _ = issue_new_session(request, response)
    return sid, True


def read_csrf_cookie(request: Request) -> str | None:
    return request.cookies.get(CSRF_COOKIE_NAME)