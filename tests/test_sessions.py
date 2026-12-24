"""Tests for user session tracking and revocation."""

from flask import Flask
from werkzeug.security import generate_password_hash

from database import db
from models import User
from security.session_service import (
    create_user_session,
    list_active_sessions,
    revoke_all_sessions,
    revoke_session,
)


def test_session_lifecycle_and_revocation():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "test-secret"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    with app.app_context():
        db.create_all()
        user = User(
            username="sessuser",
            email="sess@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        db.session.add(user)
        db.session.commit()

        with app.test_request_context("/", headers={"User-Agent": "CineBrowser/1.0"}):
            s1 = create_user_session(user.id)
        with app.test_request_context("/", headers={"User-Agent": "CineMobile/2.0"}):
            s2 = create_user_session(user.id)

        active = list_active_sessions(user.id)
        assert len(active) == 2

        assert revoke_session(user.id, s1.id) is True
        assert len(list_active_sessions(user.id)) == 1

        revoked_count = revoke_all_sessions(user.id, except_token=s2.session_token)
        assert revoked_count == 0
        assert revoke_all_sessions(user.id) == 1
        assert len(list_active_sessions(user.id)) == 0
