"""Tests for auth_api blueprint endpoints (password change & session management)."""

from flask import Flask
from flask_login import LoginManager

from blueprints.auth_api import auth_bp
from database import db
from models import User
from security.lockout import lockout_manager
from services.error_service import register_error_handlers


def _make_app():
    lockout_manager.reset_all()
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "test-secret"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["RATE_LIMIT_ENABLED"] = False
    app.config["PASSWORD_MIN_LENGTH"] = 10
    db.init_app(app)
    lm = LoginManager()
    lm.init_app(app)

    @lm.user_loader
    def load_user(uid):
        return db.session.get(User, int(uid))

    app.register_blueprint(auth_bp)
    register_error_handlers(app)
    with app.app_context():
        db.create_all()
    return app


def test_auth_blueprint_register_me_password_and_sessions():
    app = _make_app()
    client = app.test_client()

    reg = client.post(
        "/api/register",
        json={"username": "bpuser", "email": "bp@example.com", "password": "StrongPass123!"},
    )
    assert reg.status_code == 201

    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.get_json()["user"]["username"] == "bpuser"

    sessions = client.get("/api/auth/sessions")
    assert sessions.status_code == 200
    assert len(sessions.get_json()["items"]) == 1
    assert sessions.get_json()["items"][0]["is_current"] is True

    pw = client.post(
        "/api/auth/password",
        json={
            "current_password": "StrongPass123!",
            "new_password": "EvenStrongerPass99!",
        },
    )
    assert pw.status_code == 200
    assert client.post("/api/logout").status_code == 200
