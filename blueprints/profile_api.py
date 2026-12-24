"""User Profile Analytics, Viewing History, Data Export, and Notifications API blueprint."""

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from services.notification_service import (
    list_notifications,
    mark_all_notifications_read,
    mark_notification_read,
    unread_notification_count,
)
from services.profile_service import (
    clear_viewing_history,
    export_user_data,
    get_user_taste_profile,
    get_viewing_history,
)


profile_bp = Blueprint("profile_api", __name__, url_prefix="/api")


@profile_bp.get("/profile/taste")
@login_required
def api_profile_taste():
    """Return the signed-in user's genre taste breakdown and engagement stats."""
    return jsonify(get_user_taste_profile(current_user.id))


@profile_bp.get("/profile/history")
@login_required
def api_profile_history():
    """Return the user's recent viewing history."""
    return jsonify({"items": get_viewing_history(current_user.id, limit=24)})


@profile_bp.delete("/profile/history")
@login_required
def api_clear_profile_history():
    """Clear the signed-in user's viewing history."""
    removed = clear_viewing_history(current_user.id)
    return jsonify({"removed": removed})


@profile_bp.get("/profile/export")
@login_required
def api_profile_export():
    """Export the user's CineMatch data as portable JSON."""
    return jsonify(export_user_data(current_user))


@profile_bp.get("/notifications")
@login_required
def api_list_notifications():
    """List in-app notifications and unread count for the signed-in user."""
    unread_only = request.args.get("unread_only", "false").lower() == "true"
    return jsonify(
        {
            "items": list_notifications(current_user.id, unread_only=unread_only),
            "unread_count": unread_notification_count(current_user.id),
        }
    )


@profile_bp.post("/notifications/<int:notification_id>/read")
@login_required
def api_mark_notification_read(notification_id: int):
    if not mark_notification_read(current_user.id, notification_id):
        return jsonify({"error": "Notification not found."}), 404
    return jsonify({"unread_count": unread_notification_count(current_user.id)})


@profile_bp.post("/notifications/read-all")
@login_required
def api_mark_all_notifications_read():
    updated = mark_all_notifications_read(current_user.id)
    return jsonify({"marked_read": updated, "unread_count": 0})
