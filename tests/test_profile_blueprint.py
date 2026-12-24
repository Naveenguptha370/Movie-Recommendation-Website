"""Tests for profile_api blueprint (taste, history, export, notifications)."""

from blueprints.profile_api import profile_bp
from models import User
from services.notification_service import create_notification
from tests.conftest import register


def test_profile_blueprint_taste_history_export_and_notifications(app):
    app.register_blueprint(profile_bp)
    client = app.test_client()
    register(client, username="prof_bp", email="prof_bp@example.com")

    client.get("/api/movies/1")
    client.post("/api/ratings", json={"movie_id": 1, "rating": 5})

    taste = client.get("/api/profile/taste")
    assert taste.status_code == 200
    assert taste.get_json()["counts"]["ratings"] == 1

    history = client.get("/api/profile/history")
    assert history.status_code == 200
    assert len(history.get_json()["items"]) == 1

    export = client.get("/api/profile/export")
    assert export.status_code == 200
    assert export.get_json()["account"]["username"] == "prof_bp"

    with app.app_context():
        user = User.query.filter_by(username="prof_bp").first()
        create_notification(user.id, "Hello", "Welcome to CineMatch!")

    notifs = client.get("/api/notifications")
    assert notifs.status_code == 200
    assert notifs.get_json()["unread_count"] == 1

    assert client.post("/api/notifications/read-all").status_code == 200
    assert client.delete("/api/profile/history").status_code == 200
