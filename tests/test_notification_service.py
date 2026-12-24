"""Tests for in-app notification service."""

from werkzeug.security import generate_password_hash

from database import db
from models import User
from services.notification_service import (
    create_notification,
    list_notifications,
    mark_all_notifications_read,
    mark_notification_read,
    unread_notification_count,
)


def test_notification_lifecycle(app):
    with app.app_context():
        user = User(
            username="notif_u",
            email="notif@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        db.session.add(user)
        db.session.commit()

        n1 = create_notification(user.id, "Welcome", "Explore CineMatch recommendations.", kind="welcome")
        create_notification(user.id, "New Picks", "Fresh picks are ready.", kind="recommendation")

        assert unread_notification_count(user.id) == 2
        assert len(list_notifications(user.id)) == 2

        assert mark_notification_read(user.id, n1.id) is True
        assert unread_notification_count(user.id) == 1

        assert mark_all_notifications_read(user.id) == 1
        assert unread_notification_count(user.id) == 0
