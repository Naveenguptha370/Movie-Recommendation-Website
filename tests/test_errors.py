"""Tests for centralized domain exceptions and HTTP error handlers."""

from flask import Flask

from services.error_service import (
    ConflictError,
    NotFoundError,
    RateLimitError,
    ValidationError,
    register_error_handlers,
)


def _make_app():
    app = Flask(__name__, template_folder="../templates")
    register_error_handlers(app)

    @app.get("/api/fail-validation")
    def fail_validation():
        raise ValidationError("Invalid genre filter.", details={"field": "genre"})

    @app.get("/api/fail-conflict")
    def fail_conflict():
        raise ConflictError("Already in watchlist.")

    @app.get("/api/fail-ratelimit")
    def fail_ratelimit():
        raise RateLimitError("Too many requests.")

    @app.get("/api/fail-notfound")
    def fail_notfound():
        raise NotFoundError("Movie not found.")

    @app.get("/api/crash")
    def crash():
        raise RuntimeError("sensitive internal trace")

    return app


def test_api_domain_errors_return_standardized_json():
    app = _make_app()
    client = app.test_client()

    res = client.get("/api/fail-validation")
    assert res.status_code == 400
    data = res.get_json()
    assert data["error"] == "Invalid genre filter."
    assert data["code"] == "validation_error"
    assert data["details"] == {"field": "genre"}

    assert client.get("/api/fail-conflict").status_code == 409
    assert client.get("/api/fail-ratelimit").status_code == 429
    assert client.get("/api/fail-notfound").status_code == 404


def test_unexpected_api_error_hides_internal_exception_details():
    app = _make_app()
    client = app.test_client()
    res = client.get("/api/crash")
    assert res.status_code == 500
    data = res.get_json()
    assert data["code"] == "internal_error"
    assert "sensitive internal trace" not in data["error"]
