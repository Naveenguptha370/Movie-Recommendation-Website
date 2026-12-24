"""Centralized application exceptions and HTTP error handlers."""

from flask import g, jsonify, render_template, request
from flask_wtf.csrf import CSRFError
from werkzeug.exceptions import HTTPException


class AppError(Exception):
    """Base domain exception mapped to a consistent HTTP JSON/HTML response."""

    status_code = 400
    error_code = "bad_request"

    def __init__(self, message: str, status_code=None, error_code=None, details=None):
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        if error_code is not None:
            self.error_code = error_code
        self.details = details


class ValidationError(AppError):
    status_code = 400
    error_code = "validation_error"


class AuthenticationError(AppError):
    status_code = 401
    error_code = "authentication_required"


class AuthorizationError(AppError):
    status_code = 403
    error_code = "forbidden"


class NotFoundError(AppError):
    status_code = 404
    error_code = "not_found"


class ConflictError(AppError):
    status_code = 409
    error_code = "conflict"


class RateLimitError(AppError):
    status_code = 429
    error_code = "rate_limit_exceeded"


class ExternalServiceError(AppError):
    status_code = 502
    error_code = "upstream_unavailable"


def is_api_request() -> bool:
    """Determine whether the current request expects a JSON error payload."""
    if request.path.startswith("/api/"):
        return True
    best = request.accept_mimetypes.best_match(["application/json", "text/html"])
    return (
        best == "application/json"
        and request.accept_mimetypes[best] > request.accept_mimetypes["text/html"]
    )


def build_error_payload(message: str, code: str = "error", details=None) -> dict:
    """Build a safe, standardized JSON error envelope."""
    payload = {
        "error": message,
        "code": code,
    }
    req_id = getattr(g, "request_id", None)
    if req_id:
        payload["request_id"] = req_id
    if details is not None:
        payload["details"] = details
    return payload


def register_error_handlers(app) -> None:
    """Register global error handlers for domain errors, CSRF, and HTTP exceptions."""

    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        if is_api_request():
            return (
                jsonify(
                    build_error_payload(
                        error.message, code=error.error_code, details=error.details
                    )
                ),
                error.status_code,
            )
        return (
            render_template(
                "error.html",
                page_title=error.message,
                status_code=error.status_code,
                error_message=error.message,
            ),
            error.status_code,
        )

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error: CSRFError):
        message = "Security token expired or missing. Refresh and try again."
        if is_api_request():
            return jsonify(build_error_payload(message, code="csrf_error")), 400
        return (
            render_template(
                "error.html",
                page_title="Session expired",
                status_code=400,
                error_message=message,
            ),
            400,
        )

    @app.errorhandler(404)
    def handle_not_found(_error):
        if is_api_request():
            return jsonify(build_error_payload("Resource not found.", code="not_found")), 404
        return render_template("404.html", page_title="Page not found"), 404

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        code = error.code or 500
        message = error.description or "Request failed."
        if is_api_request():
            return jsonify(build_error_payload(message, code=f"http_{code}")), code
        return (
            render_template(
                "error.html",
                page_title=error.name,
                status_code=code,
                error_message=message,
            ),
            code,
        )

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        app.logger.exception("Unhandled application error: %s", error)
        message = "An unexpected error occurred."
        if is_api_request():
            return jsonify(build_error_payload(message, code="internal_error")), 500
        return (
            render_template(
                "error.html",
                page_title="Server error",
                status_code=500,
                error_message=message,
            ),
            500,
        )
