"""Extended Admin Analytics, Bulk Catalog, Moderation, Audit, and Cache API blueprint."""

from functools import wraps

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from cache.query_cache import invalidate_catalog_caches
from security.audit import list_audit_events
from services.admin_service import (
    bulk_import_movies,
    list_moderation_reports,
    resolve_moderation_report,
    update_user_role_safe,
)
from services.analytics_service import (
    get_catalog_analytics,
    get_platform_overview_stats,
    get_recommendation_analytics,
    run_recommendation_quality_audit,
)
from services.error_service import AuthorizationError, ValidationError


admin_bp = Blueprint("admin_api", __name__, url_prefix="/api/admin")


def _admin_only(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user.is_admin:
            raise AuthorizationError("Administrator access is required.")
        return view(*args, **kwargs)

    return wrapped


def _json_body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")
    return data


@admin_bp.get("/analytics")
@_admin_only
def api_admin_analytics():
    """Return platform overview, catalog distribution, and recommendation analytics."""
    return jsonify(
        {
            "overview": get_platform_overview_stats(),
            "catalog": get_catalog_analytics(),
            "recommendations": get_recommendation_analytics(days=30),
        }
    )


@admin_bp.get("/quality-audit")
@_admin_only
def api_admin_quality_audit():
    """Run offline coverage and diversity evaluation on the recommendation engine."""
    return jsonify(run_recommendation_quality_audit(sample_users_limit=10, k=10))


@admin_bp.post("/movies/bulk")
@_admin_only
def api_admin_bulk_movies():
    """Bulk import or update catalog movies from a JSON payload."""
    data = _json_body()
    result = bulk_import_movies(data.get("movies"), actor_id=current_user.id)
    return jsonify(result), 201


@admin_bp.get("/moderation/reports")
@_admin_only
def api_admin_moderation_reports():
    status = request.args.get("status", "open")
    return jsonify({"items": list_moderation_reports(status=status)})


@admin_bp.post("/moderation/reports/<int:report_id>")
@_admin_only
def api_admin_resolve_report(report_id: int):
    data = _json_body()
    report = resolve_moderation_report(
        report_id, action=str(data.get("action", "")), actor_id=current_user.id
    )
    return jsonify({"id": report.id, "status": report.status})


@admin_bp.get("/audit")
@_admin_only
def api_admin_audit_logs():
    prefix = request.args.get("prefix")
    events = list_audit_events(action_prefix=prefix, limit=50)
    return jsonify({"items": [e.to_dict() for e in events]})


@admin_bp.post("/cache/clear")
@_admin_only
def api_admin_clear_cache():
    cleared = invalidate_catalog_caches()
    return jsonify({"cleared_entries": cleared})


@admin_bp.put("/users/<int:user_id>/role")
@_admin_only
def api_admin_update_role_safe(user_id: int):
    data = _json_body()
    user = update_user_role_safe(
        user_id, new_role=str(data.get("role", "")), actor_id=current_user.id
    )
    return jsonify({"user": user.to_dict()})
