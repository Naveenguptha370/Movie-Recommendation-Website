"""User session tracking, listing, and revocation service."""

import secrets

from flask import has_request_context, request, session as flask_session

from database import db
from models.security_models import UserSession
from models.user import utc_now


def create_user_session(user_id: int) -> UserSession:
    """Create and persist a tracked UserSession for the current login."""
    token = secrets.token_hex(24)
    user_agent = ""
    ip_address = ""
    if has_request_context():
        user_agent = (request.headers.get("User-Agent") or "")[:255]
        forwarded = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
        ip_address = (forwarded or request.remote_addr or "")[:64]
        flask_session["cm_session_token"] = token

    record = UserSession(
        user_id=user_id,
        session_token=token,
        user_agent=user_agent,
        ip_address=ip_address,
    )
    db.session.add(record)
    db.session.commit()
    return record


def list_active_sessions(user_id: int) -> list[UserSession]:
    """Return non-revoked sessions for a user ordered by most recently seen."""
    return (
        UserSession.query.filter_by(user_id=user_id, is_revoked=False)
        .order_by(UserSession.last_seen_at.desc(), UserSession.id.desc())
        .all()
    )


def revoke_session(user_id: int, session_id: int) -> bool:
    """Revoke a specific session owned by user_id."""
    record = UserSession.query.filter_by(id=session_id, user_id=user_id).first()
    if not record:
        return False
    record.is_revoked = True
    record.last_seen_at = utc_now()
    db.session.commit()
    return True


def revoke_all_sessions(user_id: int, except_token: str | None = None) -> int:
    """Revoke all active sessions for a user, optionally keeping the current one."""
    query = UserSession.query.filter_by(user_id=user_id, is_revoked=False)
    if except_token:
        query = query.filter(UserSession.session_token != except_token)
    rows = query.all()
    for row in rows:
        row.is_revoked = True
        row.last_seen_at = utc_now()
    db.session.commit()
    return len(rows)
