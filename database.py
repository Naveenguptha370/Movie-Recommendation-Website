"""Database engine configuration, SQLite pragmas, and health diagnostics."""

import time

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event, text
from sqlalchemy.engine import Engine


db = SQLAlchemy()


@event.listens_for(Engine, "connect")
def configure_sqlite_connection(connection, _connection_record):
    """Apply safe SQLite performance and integrity pragmas on each connection."""
    if connection.__class__.__module__.startswith("sqlite3"):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.execute("PRAGMA temp_store=MEMORY")
        cursor.execute("PRAGMA cache_size=-16000")
        # WAL mode improves concurrent read/write throughput for file-backed SQLite
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.close()


# Preserve legacy symbol name for any external imports
enable_sqlite_foreign_keys = configure_sqlite_connection


def check_database_health() -> dict:
    """Execute a lightweight probe to verify database connectivity and latency."""
    started = time.perf_counter()
    try:
        db.session.execute(text("SELECT 1"))
        latency_ms = round((time.perf_counter() - started) * 1000, 2)
        return {
            "status": "ok",
            "dialect": db.engine.dialect.name,
            "latency_ms": latency_ms,
        }
    except Exception as exc:
        latency_ms = round((time.perf_counter() - started) * 1000, 2)
        return {
            "status": "error",
            "error": type(exc).__name__,
            "latency_ms": latency_ms,
        }


def get_sqlite_pragmas() -> dict:
    """Inspect active SQLite pragma settings for diagnostics."""
    if db.engine.dialect.name != "sqlite":
        return {}
    pragmas = {}
    for name in ("foreign_keys", "journal_mode", "synchronous", "busy_timeout"):
        row = db.session.execute(text(f"PRAGMA {name}")).fetchone()
        pragmas[name] = row[0] if row else None
    return pragmas
