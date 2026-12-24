"""Movie review, helpfulness voting, and moderation report models."""

from sqlalchemy import CheckConstraint, Index, UniqueConstraint

from database import db
from models.user import utc_now


class MovieReview(db.Model):
    """Written movie review with optional spoiler flag and moderation status."""

    __tablename__ = "movie_reviews"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    title = db.Column(db.String(120), nullable=False)
    body = db.Column(db.Text, nullable=False)
    contains_spoilers = db.Column(db.Boolean, nullable=False, default=False)
    is_hidden = db.Column(db.Boolean, nullable=False, default=False, index=True)
    helpful_count = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

    user = db.relationship("User")
    movie = db.relationship("Movie")
    votes = db.relationship(
        "ReviewVote", back_populates="review", cascade="all, delete-orphan"
    )
    reports = db.relationship(
        "ReviewReport", back_populates="review", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_review_user_movie"),
        Index("ix_movie_reviews_movie_created", "movie_id", "created_at"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "username": self.user.username if self.user else None,
            "movie_id": self.movie_id,
            "title": self.title,
            "body": self.body,
            "contains_spoilers": self.contains_spoilers,
            "is_hidden": self.is_hidden,
            "helpful_count": self.helpful_count,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }


class ReviewVote(db.Model):
    """Upvote/downvote helpfulness record for a MovieReview."""

    __tablename__ = "review_votes"

    id = db.Column(db.Integer, primary_key=True)
    review_id = db.Column(
        db.Integer, db.ForeignKey("movie_reviews.id", ondelete="CASCADE"), nullable=False
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    is_helpful = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    review = db.relationship("MovieReview", back_populates="votes")
    user = db.relationship("User")

    __table_args__ = (
        UniqueConstraint("review_id", "user_id", name="uq_review_vote_user"),
    )


class ReviewReport(db.Model):
    """Moderation report flagged against a MovieReview."""

    __tablename__ = "review_reports"

    id = db.Column(db.Integer, primary_key=True)
    review_id = db.Column(
        db.Integer, db.ForeignKey("movie_reviews.id", ondelete="CASCADE"), nullable=False
    )
    reporter_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    reason = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="open", index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    review = db.relationship("MovieReview", back_populates="reports")
    reporter = db.relationship("User")

    __table_args__ = (
        UniqueConstraint("review_id", "reporter_id", name="uq_review_report_user"),
        CheckConstraint(
            "status IN ('open', 'resolved', 'dismissed')",
            name="ck_review_report_status",
        ),
    )
