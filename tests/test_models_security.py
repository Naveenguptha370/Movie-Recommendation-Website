"""Tests for Notification, AuditLog, UserSession, and Collection models."""

from flask import Flask
from werkzeug.security import generate_password_hash

from database import db
from models import Movie, User
from models.collections import Collection, CollectionMovie
from models.security_models import AuditLog, Notification, UserSession


def _make_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    with app.app_context():
        db.create_all()
    return app


def test_security_and_collection_models():
    app = _make_app()
    with app.app_context():
        user = User(
            username="secuser",
            email="sec@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        movie = Movie(title="Collection Film", genre=["Drama"], rating=8.0, popularity=30.0)
        db.session.add_all([user, movie])
        db.session.commit()

        notif = Notification(
            user_id=user.id,
            kind="recommendation",
            title="New picks ready",
            message="We updated your weekly recommendations.",
        )
        audit = AuditLog(
            actor_id=user.id,
            action="user.login",
            target_type="user",
            target_id=str(user.id),
            ip_address="127.0.0.1",
        )
        session = UserSession(
            user_id=user.id,
            session_token="tok_abc123",
            user_agent="pytest",
            ip_address="127.0.0.1",
        )
        col = Collection(slug="sci-fi-essentials", title="Sci-Fi Essentials", is_featured=True)
        db.session.add_all([notif, audit, session, col])
        db.session.commit()

        db.session.add(CollectionMovie(collection_id=col.id, movie_id=movie.id, display_order=1))
        db.session.commit()

        assert notif.to_dict()["is_read"] is False
        assert audit.to_dict()["action"] == "user.login"
        assert col.to_dict()["movie_count"] == 1
