"""Tests for immutable security and administrative audit logging."""

from flask import Flask
from werkzeug.security import generate_password_hash

from database import db
from models import User
from security.audit import list_audit_events, record_audit_event


def test_record_and_filter_audit_events():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)

    with app.app_context():
        db.create_all()
        user = User(
            username="auditor",
            email="audit@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
            role="admin",
        )
        db.session.add(user)
        db.session.commit()

        with app.test_request_context("/", headers={"X-Forwarded-For": "203.0.113.10"}):
            record_audit_event(
                "admin.movie.create",
                actor_id=user.id,
                target_type="movie",
                target_id=42,
                metadata={"title": "Dune"},
            )
            record_audit_event("auth.login.success", actor_id=user.id)

        admin_events = list_audit_events(action_prefix="admin.")
        assert len(admin_events) == 1
        assert admin_events[0].ip_address == "203.0.113.10"
        assert admin_events[0].metadata_json["title"] == "Dune"
