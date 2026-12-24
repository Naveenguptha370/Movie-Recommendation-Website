"""Tests for MovieReview, ReviewVote, and ReviewReport models."""

import pytest
from flask import Flask
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from database import db
from models import Movie, User
from models.reviews import MovieReview, ReviewReport, ReviewVote


def _make_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    with app.app_context():
        db.create_all()
    return app


def test_review_vote_and_report_constraints():
    app = _make_app()
    with app.app_context():
        author = User(
            username="critic1",
            email="critic1@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        reader = User(
            username="reader1",
            email="reader1@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        movie = Movie(title="Reviewed Film", genre=["Thriller"], rating=7.9, popularity=40.0)
        db.session.add_all([author, reader, movie])
        db.session.commit()

        review = MovieReview(
            user_id=author.id,
            movie_id=movie.id,
            title="Gripping pacing",
            body="Tightly directed with memorable sound design.",
            contains_spoilers=False,
        )
        db.session.add(review)
        db.session.commit()
        assert review.to_dict()["username"] == "critic1"

        vote = ReviewVote(review_id=review.id, user_id=reader.id, is_helpful=True)
        report = ReviewReport(review_id=review.id, reporter_id=reader.id, reason="Off-topic")
        db.session.add_all([vote, report])
        db.session.commit()

        db.session.add(ReviewVote(review_id=review.id, user_id=reader.id, is_helpful=False))
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()
