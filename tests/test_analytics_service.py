"""Tests for platform, catalog, and recommendation analytics service."""

from werkzeug.security import generate_password_hash

from database import db
from models import Movie, RecommendationFeedback, RecommendationLog, User, Watchlist
from services.analytics_service import (
    get_catalog_analytics,
    get_platform_overview_stats,
    get_recommendation_analytics,
    run_recommendation_quality_audit,
)


def test_analytics_service_reports_platform_and_rec_metrics(app):
    with app.app_context():
        user = User(
            username="analytics_u",
            email="analytics@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        db.session.add(user)
        db.session.commit()
        movie = Movie.query.first()

        db.session.add(Watchlist(user_id=user.id, movie_id=movie.id))
        db.session.add(
            RecommendationLog(
                user_id=user.id,
                movie_id=movie.id,
                algorithm="hybrid",
                score=0.88,
                rank_position=1,
            )
        )
        db.session.add(
            RecommendationFeedback(
                user_id=user.id,
                movie_id=movie.id,
                action="clicked",
                algorithm="hybrid",
            )
        )
        db.session.commit()

        overview = get_platform_overview_stats()
        assert overview["movies"] >= 120
        assert overview["recommendations_logged"] == 1

        rec_stats = get_recommendation_analytics(days=30)
        assert rec_stats["engagement_rate_percent"] == 100.0
        assert rec_stats["by_algorithm"]["hybrid"] == 1

        cat_stats = get_catalog_analytics()
        assert cat_stats["total_movies"] >= 120
        assert len(cat_stats["most_saved"]) == 1

        audit = run_recommendation_quality_audit(sample_users_limit=5, k=5)
        assert audit["users_evaluated"] >= 1
        assert audit["coverage"] > 0
