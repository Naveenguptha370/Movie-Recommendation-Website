"""User activity, search history, and recommendation telemetry models."""

from sqlalchemy import CheckConstraint, Index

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


class SearchHistory(db.Model):
    """Stores recent user search queries for personalization and analytics."""

    __tablename__ = "search_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=True
    )
    query = db.Column(db.String(200), nullable=False, index=True)
    result_count = db.Column(db.Integer, nullable=False, default=0)
    filters_json = db.Column(db.JSON, nullable=False, default=dict)
    searched_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User")

    __table_args__ = (Index("ix_search_user_time", "user_id", "searched_at"),)

    def to_dict(self):
        return {
            "id": self.id,
            "query": self.query,
            "result_count": self.result_count,
            "filters": self.filters_json or {},
            "searched_at": self.searched_at.isoformat(),
        }


class RecommendationLog(db.Model):
    """Records generated recommendations with algorithm attribution and score."""

    __tablename__ = "recommendation_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    algorithm = db.Column(db.String(40), nullable=False, default="hybrid", index=True)
    score = db.Column(db.Float, nullable=False, default=0.0)
    rank_position = db.Column(db.Integer, nullable=False, default=1)
    explanation = db.Column(db.String(280), nullable=False, default="")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User")
    movie = db.relationship("Movie")

    __table_args__ = (
        Index("ix_rec_log_user_created", "user_id", "created_at"),
        Index("ix_rec_log_algo", "algorithm", "created_at"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "movie_id": self.movie_id,
            "algorithm": self.algorithm,
            "score": round(self.score, 4),
            "rank_position": self.rank_position,
            "explanation": self.explanation,
            "created_at": self.created_at.isoformat(),
        }


class RecommendationFeedback(db.Model):
    """Explicit user feedback on a recommended movie (clicked, saved, dismissed, liked)."""

    __tablename__ = "recommendation_feedback"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    action = db.Column(db.String(24), nullable=False, index=True)
    algorithm = db.Column(db.String(40), nullable=False, default="hybrid")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User")
    movie = db.relationship("Movie")

    __table_args__ = (
        CheckConstraint(
            "action IN ('clicked', 'saved', 'liked', 'dismissed', 'watched')",
            name="ck_rec_feedback_action",
        ),
        Index("ix_rec_feedback_user_movie", "user_id", "movie_id"),
    )
