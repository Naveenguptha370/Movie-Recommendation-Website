"""Tests for structured logging and request correlation middleware."""

import json
import logging

from flask import Flask, jsonify

from services.logging_service import JsonLogFormatter, configure_logging, get_logger


def test_json_log_formatter_includes_request_context():
    app = Flask(__name__)
    formatter = JsonLogFormatter()
    with app.test_request_context("/api/movies?q=matrix", method="GET"):
        record = logging.LogRecord(
            name="cinematch.test",
            level=logging.INFO,
            pathname=__file__,
            lineno=10,
            msg="Loaded %s items",
            args=(5,),
            exc_info=None,
        )
        record.extra_fields = {"count": 5}
        rendered = formatter.format(record)
        data = json.loads(rendered)
        assert data["level"] == "INFO"
        assert data["message"] == "Loaded 5 items"
        assert data["method"] == "GET"
        assert data["path"] == "/api/movies"
        assert data["count"] == 5


def test_configure_logging_attaches_request_id_header():
    app = Flask(__name__)
    app.config["LOG_JSON"] = False
    configure_logging(app)

    @app.get("/ping")
    def ping():
        return jsonify({"ok": True})

    client = app.test_client()
    res = client.get("/ping", headers={"X-Request-ID": "trace-abc-123"})
    assert res.status_code == 200
    assert res.headers.get("X-Request-ID") == "trace-abc-123"

    auto_res = client.get("/ping")
    assert auto_res.status_code == 200
    assert len(auto_res.headers.get("X-Request-ID", "")) == 12


def test_get_logger_namespaces_child_loggers():
    logger = get_logger("recommendations")
    assert logger.name == "cinematch.recommendations"
    root = get_logger("cinematch")
    assert root.name == "cinematch"
