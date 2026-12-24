"""Immutable security and administrative audit logging service."""

from flask import has_request_context, request

from database import db
from models.security_models import AuditLog


def record_audit_event(
    action: str,
    actor_id: int | None = None,
    target_type: str = "",
    target_id: str | int = "",
    metadata: dict | None = None,
    commit: bool = True,
) -> AuditLog:
    """Persist an immutable AuditLog record for security or admin actions."""
    ip_address = ""
    if has_request_context():
        forwarded = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
        ip_address = (forwarded or request.remote_addr or "")[:64]

    entry = AuditLog(
        actor_id=actor_id,
        action=action[:80],
        target_type=str(target_type)[:40],
        target_id=str(target_id)[:64],
        ip_address=ip_address,
        metadata_json=metadata or {},
    )
    db.session.add(entry)
    if commit:
        db.session.commit()
    return entry


def list_audit_events(
    action_prefix: str | None = None,
    actor_id: int | None = None,
    limit: int = 50,
) -> list[AuditLog]:
    """Query recent audit events with optional action prefix and actor filters."""
    limit = max(1, min(int(limit), 200))
    query = AuditLog.query
    if action_prefix:
        query = query.filter(AuditLog.action.startswith(action_prefix))
    if actor_id is not None:
        query = query.filter(AuditLog.actor_id == actor_id)
    return query.order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(limit).all()
