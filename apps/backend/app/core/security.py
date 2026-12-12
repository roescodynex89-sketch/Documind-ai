"""Signed session cookie + CSRF token utilities.

Session identity:
  - A random 32-byte token is signed with SESSION_SECRET via itsdangerous.
  - The *raw token* is the session ID stored in the DB.
  - The *signed token* lives in the HTTP-only cookie.
  - Tampering invalidates signature -> treated as no session.
  - TTL enforced by MaxAge on the serializer.

CSRF (double-submit):
  - A separate random token is issued alongside the session cookie
    (non-HttpOnly so JS can read it, per double-submit pattern).
  - Client must echo it in `X-CSRF-Token` header on write requests.
  - Mismatch -> 403 CSRF_FAILED.
"""
from __future__ import annotations

import hmac
import secrets
from typing import Any

from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.core.config import settings
from app.core.errors import CSRFError

_serializer = URLSafeTimedSerializer(
    secret_key=settings.SESSION_SECRET,
    salt="documind.session.v1",
)

CSRF_COOKIE_NAME = "documind_csrf"
CSRF_HEADER_NAME = "X-CSRF-Token"


# ---------------------------------------------------------------------------
# Session signing
# ---------------------------------------------------------------------------
def generate_session_token() -> str:
    """Create a brand new opaque session token (the DB key)."""
    return secrets.token_urlsafe(32)


def sign_session_token(raw_token: str) -> str:
    """Wrap the raw token in a signed, time-limited envelope."""
    return _serializer.dumps({"sid": raw_token})


def verify_session_cookie(signed: str) -> str | None:
    """Return raw session token if signature+TTL valid, else None."""
    try:
        payload: dict[str, Any] = _serializer.loads(
            signed, max_age=settings.SESSION_TTL_SECONDS
        )
    except (BadSignature, SignatureExpired):
        return None
    sid = payload.get("sid")
    return sid if isinstance(sid, str) and sid else None


# ---------------------------------------------------------------------------
# CSRF
# ---------------------------------------------------------------------------
def generate_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def verify_csrf(cookie_token: str | None, header_token: str | None) -> None:
    """Raise CSRFError if either token is missing or they differ.

    Uses constant-time compare to avoid timing leaks.
    """
    if not cookie_token or not header_token:
        raise CSRFError("Missing CSRF token.")
    if not hmac.compare_digest(cookie_token, header_token):
        raise CSRFError("CSRF token mismatch.")


def set_session_cookies(response, *, signed_session: str, csrf_token: str) -> None:
    """Apply session + CSRF cookies to a FastAPI response."""
    common = dict(
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        path="/",
    )
    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=signed_session,
        httponly=True,
        max_age=settings.SESSION_TTL_SECONDS,
        **common,
    )
    # CSRF cookie must be readable by JS -> NOT HttpOnly
    response.set_cookie(
        key=CSRF_COOKIE_NAME,
        value=csrf_token,
        httponly=False,
        max_age=settings.SESSION_TTL_SECONDS,
        **common,
    )