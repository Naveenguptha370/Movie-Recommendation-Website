"""User engagement models: watchlists and ratings."""

from sqlalchemy import CheckConstraint, Index, UniqueConstraint

from database import db
from models.user import utc_now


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
