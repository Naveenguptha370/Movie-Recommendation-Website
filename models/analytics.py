"""User activity and recommendation analytics models."""

from sqlalchemy import Index

from database import db
from models.user import utc_now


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
