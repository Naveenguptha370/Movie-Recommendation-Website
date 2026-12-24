"""Tests for database pragmas, foreign keys, and health diagnostics."""

from flask import Flask

from database import check_database_health, db, get_sqlite_pragmas


def test_sqlite_pragmas_and_health_check():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    with app.app_context():
        health = check_database_health()
        assert health["status"] == "ok"
        assert health["dialect"] == "sqlite"
        assert health["latency_ms"] >= 0

        pragmas = get_sqlite_pragmas()
        assert pragmas["foreign_keys"] == 1
        assert pragmas["busy_timeout"] == 5000
