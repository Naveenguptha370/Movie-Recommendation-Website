"""Tests for HTTP security headers middleware."""

from flask import Flask

from security.headers import register_security_headers


def test_security_headers_applied_to_responses():
    app = Flask(__name__)
    app.config["APP_ENV"] = "production"
    register_security_headers(app)

    @app.get("/")
    def index():
        return "ok"

    client = app.test_client()
    res = client.get("/")
    assert res.status_code == 200
    assert res.headers["X-Content-Type-Options"] == "nosniff"
    assert res.headers["X-Frame-Options"] == "DENY"
    assert res.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert "Content-Security-Policy" in res.headers
    assert "Strict-Transport-Security" in res.headers
