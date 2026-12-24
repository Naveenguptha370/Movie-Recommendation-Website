"""SQLAlchemy query profiler and slow-query logger for performance monitoring."""

import time
from contextlib import contextmanager

from flask import g, has_request_context
from sqlalchemy import event

from services.logging_service import get_logger


logger = get_logger("db_profiler")


class QueryProfiler:
    """Tracks per-request SQL query counts, total duration, and slow queries."""

    def __init__(self, slow_threshold_ms: float = 150.0):
        self.slow_threshold_ms = slow_threshold_ms
        self._installed = False
        self.total_queries = 0
        self.slow_queries = 0

    def init_app(self, app, db) -> None:
        """Attach SQLAlchemy cursor execute listeners if profiling is enabled."""
        if self._installed or not app.config.get("DB_PROFILER_ENABLED", True):
            return
        self.slow_threshold_ms = float(
            app.config.get("SLOW_QUERY_THRESHOLD_MS", self.slow_threshold_ms)
        )
        with app.app_context():
            engine = db.engine

        @event.listens_for(engine, "before_cursor_execute")
        def _before_cursor_execute(_conn, _cursor, _stmt, _params, context, _execmany):
            context._query_start_time = time.perf_counter()

        @event.listens_for(engine, "after_cursor_execute")
        def _after_cursor_execute(_conn, _cursor, statement, _params, context, _execmany):
            start = getattr(context, "_query_start_time", None)
            if start is None:
                return
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            self.total_queries += 1
            if has_request_context():
                g.db_query_count = getattr(g, "db_query_count", 0) + 1
                g.db_query_time_ms = getattr(g, "db_query_time_ms", 0.0) + elapsed_ms
            if elapsed_ms >= self.slow_threshold_ms:
                self.slow_queries += 1
                compact_sql = " ".join(statement.split())[:200]
                logger.warning(
                    "Slow query (%.2fms): %s",
                    elapsed_ms,
                    compact_sql,
                )

        @app.after_request
        def _expose_query_headers(response):
            if has_request_context() and hasattr(g, "db_query_count"):
                response.headers["X-DB-Queries"] = str(g.db_query_count)
                response.headers["X-DB-Time-Ms"] = f"{getattr(g, 'db_query_time_ms', 0.0):.2f}"
            return response

        self._installed = True
        app.extensions["db_profiler"] = self

    def stats(self) -> dict:
        """Return cumulative query profiler counters."""
        return {
            "installed": self._installed,
            "total_queries": self.total_queries,
            "slow_queries": self.slow_queries,
            "slow_threshold_ms": self.slow_threshold_ms,
        }


@contextmanager
def count_queries(engine):
    """Context manager that counts SQL statements executed against an engine."""
    counter = {"count": 0}

    def _listener(_conn, _cursor, _stmt, _params, _context, _execmany):
        counter["count"] += 1

    event.listen(engine, "before_cursor_execute", _listener)
    try:
        yield counter
    finally:
        event.remove(engine, "before_cursor_execute", _listener)
