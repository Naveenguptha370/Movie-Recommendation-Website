"""Security, session, notification, and audit log models."""

from sqlalchemy import Index

from database import db
from models.user import utc_now


class Notification(db.Model):
    """In-app notification for user activity, releases, or moderation updates."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    kind = db.Column(db.String(32), nullable=False, default="system", index=True)
    title = db.Column(db.String(120), nullable=False)
    message = db.Column(db.String(400), nullable=False)
    link_url = db.Column(db.String(255), nullable=False, default="")
    is_read = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User")

    __table_args__ = (Index("ix_notifications_user_read", "user_id", "is_read"),)

    def to_dict(self):
        return {
            "id": self.id,
            "kind": self.kind,
            "title": self.title,
            "message": self.message,
            "link_url": self.link_url,
            "is_read": self.is_read,
            "created_at": self.created_at.isoformat(),
        }


class AuditLog(db.Model):
    """Immutable audit trail for security and administrative actions."""

    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)
    actor_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    action = db.Column(db.String(80), nullable=False, index=True)
    target_type = db.Column(db.String(40), nullable=False, default="")
    target_id = db.Column(db.String(64), nullable=False, default="")
    ip_address = db.Column(db.String(64), nullable=False, default="")
    metadata_json = db.Column(db.JSON, nullable=False, default=dict)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    actor = db.relationship("User")

    __table_args__ = (Index("ix_audit_action_created", "action", "created_at"),)

    def to_dict(self):
        return {
            "id": self.id,
            "actor_id": self.actor_id,
            "action": self.action,
            "target_type": self.target_type,
            "target_id": self.target_id,
            "ip_address": self.ip_address,
            "metadata": self.metadata_json or {},
            "created_at": self.created_at.isoformat(),
        }


class UserSession(db.Model):
    """Tracks active user login sessions for session management & revocation."""

    __tablename__ = "user_sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    session_token = db.Column(db.String(64), nullable=False, unique=True, index=True)
    user_agent = db.Column(db.String(255), nullable=False, default="")
    ip_address = db.Column(db.String(64), nullable=False, default="")
    is_revoked = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)
    last_seen_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User")

    __table_args__ = (Index("ix_user_sessions_user", "user_id", "is_revoked"),)
