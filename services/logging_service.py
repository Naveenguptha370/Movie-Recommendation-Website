"""Structured logging and request correlation middleware for CineMatch."""

import json
import logging
import time
import uuid
from datetime import datetime, timezone

from flask import g, has_request_context, request


class JsonLogFormatter(logging.Formatter):
    """Format log records as single-line JSON with request correlation metadata."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if has_request_context():
            payload["request_id"] = getattr(g, "request_id", None)
            payload["method"] = request.method
            payload["path"] = request.path
            payload["remote_addr"] = request.remote_addr
        extra_fields = getattr(record, "extra_fields", None)
        if isinstance(extra_fields, dict):
            for key, value in extra_fields.items():
                if key not in payload:
                    payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


class PlainLogFormatter(logging.Formatter):
    """Human-readable formatter for local development and test output."""

    def format(self, record: logging.LogRecord) -> str:
        req_id = getattr(g, "request_id", "-") if has_request_context() else "-"
        base = (
            f"[{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}] "
            f"{record.levelname:<7} [{req_id}] {record.name}: {record.getMessage()}"
        )
        if record.exc_info:
            return f"{base}\n{self.formatException(record.exc_info)}"
        return base


def configure_logging(app) -> logging.Logger:
    """Attach structured logging and request lifecycle hooks to a Flask app."""
    level_name = str(app.config.get("LOG_LEVEL", "INFO")).upper()
    level = getattr(logging, level_name, logging.INFO)
    use_json = bool(app.config.get("LOG_JSON", False))

    logger = logging.getLogger("cinematch")
    logger.setLevel(level)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setLevel(level)
        handler.setFormatter(JsonLogFormatter() if use_json else PlainLogFormatter())
        logger.addHandler(handler)
    else:
        for handler in logger.handlers:
            handler.setLevel(level)
            handler.setFormatter(
                JsonLogFormatter() if use_json else PlainLogFormatter()
            )

    @app.before_request
    def _start_request_timer():
        incoming_id = request.headers.get("X-Request-ID", "").strip()
        g.request_id = incoming_id[:64] if incoming_id else uuid.uuid4().hex[:12]
        g.request_started_at = time.perf_counter()

    @app.after_request
    def _log_request_completion(response):
        req_id = getattr(g, "request_id", None)
        if req_id:
            response.headers["X-Request-ID"] = req_id
        started = getattr(g, "request_started_at", None)
        duration_ms = round((time.perf_counter() - started) * 1000, 2) if started else 0.0
        if not request.path.startswith("/static/"):
            logger.info(
                "%s %s -> %s (%.2fms)",
                request.method,
                request.path,
                response.status_code,
                duration_ms,
                extra={
                    "extra_fields": {
                        "status_code": response.status_code,
                        "duration_ms": duration_ms,
                    }
                },
            )
        return response

    app.extensions["cinematch_logger"] = logger
    return logger


def get_logger(name: str = "cinematch") -> logging.Logger:
    """Return a child logger under the cinematch namespace."""
    if name == "cinematch" or name.startswith("cinematch."):
        return logging.getLogger(name)
    return logging.getLogger(f"cinematch.{name}")
