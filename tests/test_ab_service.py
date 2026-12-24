"""Tests for deterministic A/B experiment bucketing and lift metrics."""

from werkzeug.security import generate_password_hash

from database import db
from models import Movie, RecommendationFeedback, RecommendationLog, User
from services.recommendation_ab_service import (
    EXPERIMENT_VARIANTS,
    assign_experiment_variant,
    compute_ab_experiment_metrics,
)


def test_ab_bucketing_and_metrics(app):
    v1 = assign_experiment_variant(42)
    v2 = assign_experiment_variant(42)
    assert v1 == v2
    assert v1 in EXPERIMENT_VARIANTS

    with app.app_context():
        user = User(
            username="ab_user",
            email="ab@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        db.session.add(user)
        db.session.commit()
        movie = Movie.query.first()
        db.session.add(RecommendationLog(user_id=user.id, movie_id=movie.id, algorithm="hybrid", score=0.9))
        db.session.add(RecommendationFeedback(user_id=user.id, movie_id=movie.id, action="clicked", algorithm="hybrid"))
        db.session.commit()

        metrics = compute_ab_experiment_metrics()
        assert any(arm["algorithm"] == "hybrid" and arm["ctr_percent"] == 100.0 for arm in metrics["arms"])
