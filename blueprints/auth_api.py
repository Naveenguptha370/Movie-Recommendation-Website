"""Authentication and session management API blueprint."""

from flask import Blueprint, current_app, jsonify, request, session as flask_session
from flask_login import current_user, login_required

from security.auth_service import (
    authenticate_account,
    change_account_password,
    logout_account,
    register_account,
)
from security.rate_limiter import rate_limit
from security.session_service import (
    list_active_sessions,
    revoke_all_sessions,
    revoke_session,
)
from services.error_service import ValidationError


auth_bp = Blueprint("auth_api", __name__, url_prefix="/api")


def _json_body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")
    return data


@auth_bp.post("/register")
@rate_limit(limit=20, window_seconds=60, scope="auth_register")
def api_register():
    """Register a new CineMatch account."""
    data = _json_body()
    user = register_account(
        username=data.get("username", ""),
        email=data.get("email", ""),
        password=data.get("password", ""),
    )
    return jsonify({"user": user.to_dict()}), 201


@auth_bp.post("/login")
@rate_limit(limit=20, window_seconds=60, scope="auth_login")
def api_login():
    """Authenticate with username or email and password."""
    data = _json_body()
    identifier = data.get("identifier") or data.get("username") or data.get("email") or ""
    user = authenticate_account(
        identifier=identifier,
        password=data.get("password", ""),
        remember=bool(data.get("remember", False)),
    )
    return jsonify({"user": user.to_dict()})


@auth_bp.post("/logout")
@login_required
def api_logout():
    """Sign out the current user."""
    logout_account(current_user)
    return jsonify({"message": "Signed out."})


@auth_bp.get("/auth/me")
@login_required
def api_auth_me():
    """Return the currently authenticated user profile."""
    return jsonify({"user": current_user.to_dict()})


@auth_bp.post("/auth/password")
@login_required
@rate_limit(limit=10, window_seconds=60, scope="auth_password")
def api_auth_change_password():
    """Change the authenticated user's password."""
    data = _json_body()
    change_account_password(
        current_user,
        current_password=data.get("current_password", ""),
        new_password=data.get("new_password", ""),
    )
    return jsonify({"message": "Password updated successfully."})


@auth_bp.get("/auth/sessions")
@login_required
def api_auth_sessions():
    """List active tracked sessions for the authenticated user."""
    current_token = flask_session.get("cm_session_token")
    sessions = list_active_sessions(current_user.id)
    return jsonify(
        {
            "items": [
                {
                    "id": entry.id,
                    "user_agent": entry.user_agent,
                    "ip_address": entry.ip_address,
                    "is_current": entry.session_token == current_token,
                    "created_at": entry.created_at.isoformat(),
                    "last_seen_at": entry.last_seen_at.isoformat(),
                }
                for entry in sessions
            ],
            "password_min_length": current_app.config.get("PASSWORD_MIN_LENGTH", 10),
        }
    )


@auth_bp.delete("/auth/sessions/<int:session_id>")
@login_required
def api_revoke_session(session_id: int):
    """Revoke a specific tracked session owned by the current user."""
    if not revoke_session(current_user.id, session_id):
        return jsonify({"error": "Session not found."}), 404
    return jsonify({"message": "Session revoked."})


@auth_bp.post("/auth/sessions/revoke-others")
@login_required
def api_revoke_other_sessions():
    """Revoke all tracked sessions except the caller's active session."""
    current_token = flask_session.get("cm_session_token")
    count = revoke_all_sessions(current_user.id, except_token=current_token)
    return jsonify({"revoked_count": count})
