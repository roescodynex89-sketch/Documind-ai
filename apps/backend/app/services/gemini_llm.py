"""Gemini chat adapter — async wrapper around google-genai generate_content.

Wraps the sync SDK in `asyncio.to_thread` (same reason as embedding service).
Retries transient errors; fails fast on auth/invalid.
"""
from __future__ import annotations

import asyncio
import logging

from google import genai
from google.genai import types
from google.genai.errors import ClientError, ServerError

from app.core.config import settings
from app.core.errors import ExternalServiceError

logger = logging.getLogger(__name__)

_MAX_RETRIES = 3
_RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class GeminiLLM:
    """Async `(system_prompt, user_prompt) -> str` callable."""

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
    ) -> None:
        self._client = genai.Client(api_key=api_key or settings.GEMINI_API_KEY)
        self._model = model or settings.GEMINI_CHAT_MODEL

    async def __call__(self, system: str, user: str) -> str:
        config = types.GenerateContentConfig(
            system_instruction=system,
            temperature=0.2,
            max_output_tokens=1024,
        )
        contents = [types.Content(role="user", parts=[types.Part(text=user)])]

        last_exc: Exception | None = None
        for attempt in range(1, _MAX_RETRIES + 1):
            try:
                response = await asyncio.to_thread(
                    self._client.models.generate_content,
                    model=self._model,
                    contents=contents,
                    config=config,
                )
                text = (response.text or "").strip()
                if not text:
                    return "Not found in the provided documents."
                return text
            except (ClientError, ServerError) as exc:
                status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
                if status not in _RETRYABLE_STATUS:
                    logger.error("Gemini non-retryable (status=%s): %s", status, exc)
                    raise ExternalServiceError(
                        f"Answer generation rejected: {exc}"
                    ) from exc
                last_exc = exc
                logger.warning(
                    "Gemini attempt %d/%d failed (status=%s)", attempt, _MAX_RETRIES, status
                )
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                logger.warning(
                    "Gemini attempt %d/%d raised %s", attempt, _MAX_RETRIES, type(exc).__name__
                )
            if attempt < _MAX_RETRIES:
                await asyncio.sleep(1.0 * (2 ** (attempt - 1)))

        raise ExternalServiceError(
            f"Answer generation failed after {_MAX_RETRIES} attempts: {last_exc}"
        ) from last_exc