"""Tests for authentication service, lockout integration, and password changes."""

import pytest
from flask import Flask
from flask_login import LoginManager

from database import db
from models import User
from security.auth_service import (
    authenticate_account,
    change_account_password,
    register_account,
)
from security.lockout import lockout_manager
from services.error_service import AuthenticationError, ConflictError, RateLimitError


def _make_auth_app():
    lockout_manager.reset_all()
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "test-secret"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["PASSWORD_MIN_LENGTH"] = 10
    app.config["MAX_FAILED_LOGINS"] = 3
    app.config["ACCOUNT_LOCKOUT_SECONDS"] = 60
    db.init_app(app)
    lm = LoginManager()
    lm.init_app(app)

    @lm.user_loader
    def load_user(uid):
        return db.session.get(User, int(uid))

    with app.app_context():
        db.create_all()
    return app


def test_register_authenticate_lockout_and_password_change():
    app = _make_auth_app()
    with app.app_context():
        with app.test_request_context("/api/register"):
            user = register_account("authhero", "hero@example.com", "StrongPass123!")
            assert user.id is not None

        with app.test_request_context("/api/register"):
            with pytest.raises(ConflictError):
                register_account("authhero", "other@example.com", "StrongPass123!")

        with app.test_request_context("/api/login"):
            for _ in range(3):
                with pytest.raises(AuthenticationError):
                    authenticate_account("authhero", "wrong-pass")
            with pytest.raises(RateLimitError):
                authenticate_account("authhero", "StrongPass123!")

        lockout_manager.reset_all()
        with app.test_request_context("/api/login"):
            authed = authenticate_account("hero@example.com", "StrongPass123!")
            assert authed.username == "authhero"
            change_account_password(authed, "StrongPass123!", "NewerStrongPass456!")
            reauthed = authenticate_account("authhero", "NewerStrongPass456!")
            assert reauthed.id == authed.id
