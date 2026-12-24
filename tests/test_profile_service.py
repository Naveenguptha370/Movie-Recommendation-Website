"""Tests for user taste profile, viewing history, and data export service."""

from werkzeug.security import generate_password_hash

from database import db
from models import Movie, User, UserRating, ViewingHistory, Watchlist
from services.profile_service import (
    clear_viewing_history,
    export_user_data,
    get_user_taste_profile,
    get_viewing_history,
)


def test_profile_service_taste_history_and_export(app):
    with app.app_context():
        user = User(
            username="profuser",
            email="prof@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        db.session.add(user)
        db.session.commit()

        movies = Movie.query.limit(2).all()
        db.session.add(UserRating(user_id=user.id, movie_id=movies[0].id, rating=5))
        db.session.add(Watchlist(user_id=user.id, movie_id=movies[1].id))
        db.session.add(ViewingHistory(user_id=user.id, movie_id=movies[0].id))
        db.session.add(ViewingHistory(user_id=user.id, movie_id=movies[0].id))
        db.session.commit()

        taste = get_user_taste_profile(user.id)
        assert taste["counts"]["ratings"] == 1
        assert taste["average_rating"] == 5.0

        history = get_viewing_history(user.id)
        assert len(history) == 1

        exported = export_user_data(user)
        assert exported["account"]["username"] == "profuser"
        assert len(exported["ratings"]) == 1

        removed = clear_viewing_history(user.id)
        assert removed == 2
        assert get_viewing_history(user.id) == []
