"""Tests for SearchHistory, RecommendationLog, and RecommendationFeedback models."""

import pytest
from flask import Flask
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from database import db
from models import Movie, User
from models.analytics import RecommendationFeedback, RecommendationLog, SearchHistory


def _make_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    with app.app_context():
        db.create_all()
    return app


def test_recommendation_telemetry_and_search_history():
    app = _make_app()
    with app.app_context():
        user = User(
            username="recuser",
            email="rec@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        movie = Movie(title="Telemetry Film", genre=["Sci-Fi"], rating=8.5, popularity=75.0)
        db.session.add_all([user, movie])
        db.session.commit()

        search = SearchHistory(
            user_id=user.id,
            query="sci-fi",
            result_count=4,
            filters_json={"genre": "Sci-Fi"},
        )
        log = RecommendationLog(
            user_id=user.id,
            movie_id=movie.id,
            algorithm="hybrid",
            score=0.9123,
            rank_position=1,
            explanation="Matches your interest in Sci-Fi",
        )
        feedback = RecommendationFeedback(
            user_id=user.id, movie_id=movie.id, action="clicked", algorithm="hybrid"
        )
        db.session.add_all([search, log, feedback])
        db.session.commit()

        assert search.to_dict()["result_count"] == 4
        assert log.to_dict()["score"] == 0.9123

        db.session.add(
            RecommendationFeedback(user_id=user.id, movie_id=movie.id, action="invalid_action")
        )
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()
