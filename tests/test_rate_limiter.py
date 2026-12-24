"""Tests for sliding-window rate limiter and decorator."""

from flask import Flask

from security.rate_limiter import (
    SlidingWindowRateLimiter,
    rate_limit,
    rate_limiter,
    register_rate_limit_headers,
)
from services.error_service import register_error_handlers


def test_sliding_window_limiter_blocks_after_limit():
    limiter = SlidingWindowRateLimiter()
    for _ in range(3):
        allowed, _, _ = limiter.check("client1:auth", limit=3, window_seconds=60)
        assert allowed is True

    allowed, remaining, reset_after = limiter.check("client1:auth", limit=3, window_seconds=60)
    assert allowed is False
    assert remaining == 0
    assert reset_after >= 1


def test_rate_limit_decorator_returns_429_and_headers():
    rate_limiter.reset()
    app = Flask(__name__)
    app.config["RATE_LIMIT_ENABLED"] = True
    register_error_handlers(app)
    register_rate_limit_headers(app)

    @app.get("/api/limited")
    @rate_limit(limit=2, window_seconds=60, scope="test")
    def limited():
        return {"ok": True}

    client = app.test_client()
    r1 = client.get("/api/limited")
    assert r1.status_code == 200
    assert r1.headers["X-RateLimit-Limit"] == "2"
    assert r1.headers["X-RateLimit-Remaining"] == "1"

    r2 = client.get("/api/limited")
    assert r2.status_code == 200
    assert r2.headers["X-RateLimit-Remaining"] == "0"

    r3 = client.get("/api/limited")
    assert r3.status_code == 429
    assert r3.get_json()["code"] == "rate_limit_exceeded"
