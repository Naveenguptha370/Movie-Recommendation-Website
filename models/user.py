"""User account and preference models."""

from datetime import datetime, timezone

from flask_login import UserMixin

from database import db


def utc_now():
    """Return the current UTC timestamp."""
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), nullable=False, unique=True, index=True)
    email = db.Column(db.String(255), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user", index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    watchlist_entries = db.relationship(
        "Watchlist", back_populates="user", cascade="all, delete-orphan"
    )
    ratings = db.relationship(
        "UserRating", back_populates="user", cascade="all, delete-orphan"
    )
    preferences = db.relationship(
        "UserPreference",
        back_populates="user",
        cascade="all, delete-orphan",
        uselist=False,
    )
    viewing_history = db.relationship(
        "ViewingHistory", back_populates="user", cascade="all, delete-orphan"
    )

    @property
    def is_admin(self):
        return self.role == "admin"

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.isoformat(),
        }


class UserPreference(db.Model):
    __tablename__ = "user_preferences"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    favorite_genres = db.Column(db.JSON, nullable=False, default=list)
    preferred_language = db.Column(db.String(12), nullable=False, default="en")

    user = db.relationship("User", back_populates="preferences")
