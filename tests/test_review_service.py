"""Tests for movie review creation, editing, helpfulness voting, and reporting."""

import pytest
from werkzeug.security import generate_password_hash

from database import db
from models import Movie, User
from services.error_service import ConflictError, ValidationError
from services.review_service import (
    delete_movie_review,
    list_movie_reviews,
    report_review,
    upsert_movie_review,
    vote_review_helpful,
)


def test_review_service_lifecycle(app):
    with app.app_context():
        author = User(
            username="rev_author",
            email="rev_author@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        voter = User(
            username="rev_voter",
            email="rev_voter@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        db.session.add_all([author, voter])
        db.session.commit()
        movie = Movie.query.first()

        with pytest.raises(ValidationError):
            upsert_movie_review(author.id, movie.id, "Ok", "Too short")

        review, created = upsert_movie_review(
            author.id,
            movie.id,
            "Stunning cinematography",
            "<b>Must watch</b> with incredible sound design and pacing.",
            contains_spoilers=False,
        )
        assert created is True
        assert "<b>" not in review.body

        updated = vote_review_helpful(voter.id, review.id, is_helpful=True)
        assert updated.helpful_count == 1

        report_review(voter.id, review.id, "Contains unmarked plot details")
        with pytest.raises(ConflictError):
            report_review(voter.id, review.id, "Duplicate report")

        reviews = list_movie_reviews(movie.id)
        assert len(reviews) == 1

        delete_movie_review(author.id, review.id)
        assert list_movie_reviews(movie.id) == []
