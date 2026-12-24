"""Thread-safe sliding-window rate limiter with Flask decorator and headers."""

import threading
import time
from collections import defaultdict, deque
from functools import wraps

from flask import current_app, g, request

from services.error_service import RateLimitError


class SlidingWindowRateLimiter:
    """In-memory sliding-window rate limiter keyed by client identity and scope."""

    def __init__(self):
        self._lock = threading.Lock()
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, limit: int, window_seconds: int) -> tuple[bool, int, int]:
        """Record an attempt and return (allowed, remaining, reset_seconds)."""
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._buckets[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= limit:
                oldest = bucket[0]
                reset_after = max(1, int(window_seconds - (now - oldest)) + 1)
                return False, 0, reset_after
            bucket.append(now)
            remaining = max(0, limit - len(bucket))
            return True, remaining, window_seconds

    def reset(self, key: str | None = None) -> None:
        """Clear rate-limit buckets for a specific key or all keys."""
        with self._lock:
            if key is None:
                self._buckets.clear()
            else:
                self._buckets.pop(key, None)


rate_limiter = SlidingWindowRateLimiter()


def client_identifier() -> str:
    """Derive a stable rate-limit key from the authenticated user or IP address."""
    forwarded = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
    return forwarded or request.remote_addr or "127.0.0.1"


def rate_limit(limit: int | None = None, window_seconds: int | None = None, scope: str = "default"):
    """Decorator enforcing a sliding-window rate limit on a Flask route."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not current_app.config.get("RATE_LIMIT_ENABLED", True):
                return view(*args, **kwargs)
            max_requests = int(
                limit if limit is not None else current_app.config.get("RATE_LIMIT_DEFAULT", 120)
            )
            window = int(
                window_seconds
                if window_seconds is not None
                else current_app.config.get("RATE_LIMIT_WINDOW_SECONDS", 60)
            )
            key = f"{scope}:{client_identifier()}"
            allowed, remaining, reset_after = rate_limiter.check(key, max_requests, window)
            g.rate_limit_headers = {
                "X-RateLimit-Limit": str(max_requests),
                "X-RateLimit-Remaining": str(remaining),
                "X-RateLimit-Reset": str(reset_after),
            }
            if not allowed:
                raise RateLimitError(
                    "Too many requests. Please slow down and try again shortly.",
                    details={"retry_after_seconds": reset_after},
                )
            return view(*args, **kwargs)

        return wrapped

    return decorator


def register_rate_limit_headers(app) -> None:
    """Attach rate-limit headers to responses when a route was rate-checked."""

    @app.after_request
    def _add_rate_limit_headers(response):
        headers = getattr(g, "rate_limit_headers", None)
        if isinstance(headers, dict):
            for name, value in headers.items():
                response.headers.setdefault(name, value)
        return response
