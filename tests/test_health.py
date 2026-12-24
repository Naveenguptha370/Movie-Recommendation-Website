"""Tests for health, readiness, and system info endpoints."""

from flask import Flask

from blueprints.health_api import health_bp
from database import db


def _make_health_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["APP_NAME"] = "CineMatch"
    app.config["APP_VERSION"] = "2.0.0"
    db.init_app(app)
    app.register_blueprint(health_bp)
    return app


def test_health_and_readiness_endpoints():
    app = _make_health_app()
    client = app.test_client()

    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.get_json()["status"] == "ok"

    ready_res = client.get("/ready")
    assert ready_res.status_code == 200
    ready_data = ready_res.get_json()
    assert ready_data["status"] == "ready"
    assert ready_data["database"]["status"] == "ok"

    info_res = client.get("/api/system/info")
    assert info_res.status_code == 200
    info = info_res.get_json()
    assert info["app"] == "CineMatch"
    assert "tmdb_configured" in info
