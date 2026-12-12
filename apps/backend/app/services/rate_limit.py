"""In-process token-bucket rate limiter.

Keyed by session_id. NOT distributed — requires Uvicorn --workers 1
(which our Dockerfile enforces). Documented in README.
"""
from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass, field

from app.core.errors import RateLimitError


@dataclass
class _Bucket:
    tokens: float
    last_refill: float = field(default_factory=time.monotonic)


class RateLimiter:
    """Sliding refill token bucket: `rate` tokens per `per_seconds`."""

    def __init__(self, *, rate: int, per_seconds: float = 60.0) -> None:
        self.rate = rate
        self.per_seconds = per_seconds
        self._refill_per_sec = rate / per_seconds
        self._buckets: dict[str, _Bucket] = defaultdict(
            lambda: _Bucket(tokens=float(rate))
        )

    def check(self, key: str, cost: float = 1.0) -> None:
        now = time.monotonic()
        bucket = self._buckets[key]
        elapsed = now - bucket.last_refill
        bucket.tokens = min(
            float(self.rate), bucket.tokens + elapsed * self._refill_per_sec
        )
        bucket.last_refill = now
        if bucket.tokens < cost:
            raise RateLimitError(
                f"Rate limit exceeded ({self.rate}/{int(self.per_seconds)}s). "
                "Please retry shortly."
            )
        bucket.tokens -= cost


def chat_limiter(rate: int) -> RateLimiter:
    return RateLimiter(rate=rate, per_seconds=60.0)


def upload_limiter(rate: int) -> RateLimiter:
    return RateLimiter(rate=rate, per_seconds=60.0)