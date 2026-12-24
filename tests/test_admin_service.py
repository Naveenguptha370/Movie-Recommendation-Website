"""Tests for admin bulk import, review moderation, and safe role management."""

import pytest
from werkzeug.security import generate_password_hash

from database import db
from models import Movie, User
from models.reviews import MovieReview, ReviewReport
from services.admin_service import (
    bulk_import_movies,
    list_moderation_reports,
    resolve_moderation_report,
    update_user_role_safe,
)
from services.error_service import ValidationError


def test_admin_bulk_import_and_moderation(app):
    with app.app_context():
        admin = User(
            username="admin_svc",
            email="admin_svc@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
            role="admin",
        )
        member = User(
            username="member_svc",
            email="member_svc@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        db.session.add_all([admin, member])
        db.session.commit()

        result = bulk_import_movies(
            [
                {
                    "title": "Imported Indie Gem",
                    "overview": "A thoughtful indie drama.",
                    "genres": ["Drama"],
                    "release_date": "2024-02-14",
                    "rating": 8.1,
                    "popularity": 45.0,
                }
            ],
            actor_id=admin.id,
        )
        assert result["created"] == 1
        assert Movie.query.filter_by(title="Imported Indie Gem").first() is not None

        movie = Movie.query.first()
        review = MovieReview(
            user_id=member.id,
            movie_id=movie.id,
            title="Test Review",
            body="Detailed review text for testing moderation.",
        )
        db.session.add(review)
        db.session.flush()
        report = ReviewReport(
            review_id=review.id, reporter_id=admin.id, reason="Needs review"
        )
        db.session.add(report)
        db.session.commit()

        assert len(list_moderation_reports("open")) == 1
        resolve_moderation_report(report.id, "hide_review", actor_id=admin.id)
        assert review.is_hidden is True

        with pytest.raises(ValidationError):
            update_user_role_safe(admin.id, "user", actor_id=admin.id)
        updated = update_user_role_safe(member.id, "admin", actor_id=admin.id)
        assert updated.role == "admin"
