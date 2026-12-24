"""Health, readiness, and safe system diagnostics endpoints."""

import time
from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify

from database import check_database_health


health_bp = Blueprint("health", __name__)
_START_TIME = time.monotonic()


@health_bp.get("/health")
def health_check():
    """Lightweight liveness probe returning 200 when the app process is responsive."""
    return jsonify(
        {
            "status": "ok",
            "service": current_app.config.get("APP_NAME", "CineMatch"),
            "version": current_app.config.get("APP_VERSION", "2.0.0"),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )


@health_bp.get("/ready")
def readiness_check():
    """Readiness probe verifying database connectivity."""
    db_status = check_database_health()
    is_ready = db_status.get("status") == "ok"
    payload = {
        "status": "ready" if is_ready else "degraded",
        "database": db_status,
        "uptime_seconds": round(time.monotonic() - _START_TIME, 2),
    }
    return jsonify(payload), (200 if is_ready else 503)


@health_bp.get("/api/system/info")
def system_info():
    """Return non-sensitive runtime capabilities for the frontend and monitoring."""
    return jsonify(
        {
            "app": current_app.config.get("APP_NAME", "CineMatch"),
            "version": current_app.config.get("APP_VERSION", "2.0.0"),
            "environment": current_app.config.get("APP_ENV", "development"),
            "tmdb_configured": bool(current_app.config.get("TMDB_API_KEY")),
            "cache_enabled": bool(current_app.config.get("CACHE_ENABLED", True)),
            "rate_limit_enabled": bool(current_app.config.get("RATE_LIMIT_ENABLED", True)),
            "uptime_seconds": round(time.monotonic() - _START_TIME, 2),
        }
    )
