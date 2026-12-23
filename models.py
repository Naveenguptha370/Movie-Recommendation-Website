from datetime import datetime, timezone

from flask_login import UserMixin
from sqlalchemy import CheckConstraint, Index, UniqueConstraint

from database import db


def utc_now():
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


class Movie(db.Model):
    __tablename__ = "movies"

    id = db.Column(db.Integer, primary_key=True)
    tmdb_id = db.Column(db.Integer, nullable=True, unique=True, index=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    overview = db.Column(db.Text, nullable=False, default="")
    poster_url = db.Column(db.String(1024), nullable=False, default="")
    backdrop_url = db.Column(db.String(1024), nullable=False, default="")
    release_date = db.Column(db.Date, nullable=True, index=True)
    rating = db.Column(db.Float, nullable=False, default=0)
    popularity = db.Column(db.Float, nullable=False, default=0, index=True)
    runtime = db.Column(db.Integer, nullable=True)
    genre = db.Column(db.JSON, nullable=False, default=list)
    director = db.Column(db.String(255), nullable=False, default="")
    cast_members = db.Column(db.JSON, nullable=False, default=list)
    trailer_url = db.Column(db.String(1024), nullable=False, default="")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    watchlist_entries = db.relationship(
        "Watchlist", back_populates="movie", cascade="all, delete-orphan"
    )
    user_ratings = db.relationship(
        "UserRating", back_populates="movie", cascade="all, delete-orphan"
    )
    viewing_history = db.relationship(
        "ViewingHistory", back_populates="movie", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_movies_rating_popularity", "rating", "popularity"),
    )

    def to_dict(self, user_rating=None, average_user_rating=None, rating_count=None):
        return {
            "id": self.id,
            "tmdb_id": self.tmdb_id,
            "title": self.title,
            "overview": self.overview,
            "poster_url": self.poster_url,
            "backdrop_url": self.backdrop_url,
            "release_date": self.release_date.isoformat() if self.release_date else None,
            "year": self.release_date.year if self.release_date else None,
            "rating": self.rating,
            "popularity": self.popularity,
            "runtime": self.runtime,
            "genre": self.genre or [],
            "director": self.director,
            "cast": self.cast_members or [],
            "trailer_url": self.trailer_url,
            "average_user_rating": average_user_rating,
            "rating_count": rating_count or 0,
            "user_rating": user_rating,
        }


class Watchlist(db.Model):
    __tablename__ = "watchlist"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    added_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="watchlist_entries")
    movie = db.relationship("Movie", back_populates="watchlist_entries")

    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_watchlist_user_movie"),
        Index("ix_watchlist_user_added", "user_id", "added_at"),
    )


class UserRating(db.Model):
    __tablename__ = "user_ratings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    rating = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="ratings")
    movie = db.relationship("Movie", back_populates="user_ratings")

    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_user_rating_user_movie"),
        CheckConstraint("rating >= 1 AND rating <= 5", name="ck_user_rating_range"),
        Index("ix_user_ratings_movie", "movie_id"),
    )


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


class ViewingHistory(db.Model):
    __tablename__ = "viewing_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    viewed_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="viewing_history")
    movie = db.relationship("Movie", back_populates="viewing_history")

    __table_args__ = (Index("ix_viewing_user_viewed", "user_id", "viewed_at"),)
