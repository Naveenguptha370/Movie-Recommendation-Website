"""In-app notification service for user engagement and system alerts."""

from database import db
from models.security_models import Notification


def create_notification(
    user_id: int,
    title: str,
    message: str,
    kind: str = "system",
    link_url: str = "",
    commit: bool = True,
) -> Notification:
    """Create a new in-app notification for a user."""
    notif = Notification(
        user_id=user_id,
        kind=kind[:32],
        title=title[:120],
        message=message[:400],
        link_url=link_url[:255],
    )
    db.session.add(notif)
    if commit:
        db.session.commit()
    return notif


def list_notifications(user_id: int, unread_only: bool = False, limit: int = 30) -> list[dict]:
    """List notifications for a user ordered by newest first."""
    limit = max(1, min(int(limit), 100))
    query = Notification.query.filter_by(user_id=user_id)
    if unread_only:
        query = query.filter_by(is_read=False)
    rows = query.order_by(Notification.created_at.desc(), Notification.id.desc()).limit(limit).all()
    return [row.to_dict() for row in rows]


def unread_notification_count(user_id: int) -> int:
    """Return the count of unread notifications for a user."""
    return Notification.query.filter_by(user_id=user_id, is_read=False).count()


def mark_notification_read(user_id: int, notification_id: int) -> bool:
    """Mark a single notification owned by user_id as read."""
    notif = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
    if not notif:
        return False
    notif.is_read = True
    db.session.commit()
    return True


def mark_all_notifications_read(user_id: int) -> int:
    """Mark all unread notifications for a user as read."""
    updated = (
        Notification.query.filter_by(user_id=user_id, is_read=False)
        .update({"is_read": True})
    )
    db.session.commit()
    return updated
