"""Tests for SQLAlchemy query profiler and query counting context manager."""

from flask import Flask
from sqlalchemy import text

from database import db
from services.db_profiler import QueryProfiler, count_queries


def test_query_profiler_counts_queries_and_sets_headers():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["DB_PROFILER_ENABLED"] = True
    app.config["SLOW_QUERY_THRESHOLD_MS"] = 1000.0
    db.init_app(app)

    profiler = QueryProfiler()
    profiler.init_app(app, db)

    @app.get("/check")
    def check():
        db.session.execute(text("SELECT 1"))
        db.session.execute(text("SELECT 2"))
        return {"ok": True}

    client = app.test_client()
    res = client.get("/check")
    assert res.status_code == 200
    assert int(res.headers.get("X-DB-Queries", "0")) >= 2
    assert profiler.stats()["total_queries"] >= 2


def test_count_queries_context_manager():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    with app.app_context():
        with count_queries(db.engine) as counter:
            db.session.execute(text("SELECT 1"))
            db.session.execute(text("SELECT 2"))
        assert counter["count"] == 2
