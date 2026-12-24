"""Tests for favorites, custom lists, and watchlist CSV export service."""

import pytest
from werkzeug.security import generate_password_hash

from database import db
from models import Movie, User, Watchlist
from services.error_service import ConflictError, NotFoundError
from services.watchlist_service import (
    add_movie_to_list,
    add_to_favorites,
    create_user_list,
    delete_user_list,
    export_watchlist_csv,
    list_favorites,
    remove_from_favorites,
    remove_movie_from_list,
)


def test_favorites_custom_lists_and_csv_export(app):
    with app.app_context():
        user = User(
            username="wluser",
            email="wl@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        db.session.add(user)
        db.session.commit()
        movie = Movie.query.first()

        add_to_favorites(user.id, movie.id)
        assert len(list_favorites(user.id)) == 1
        with pytest.raises(ConflictError):
            add_to_favorites(user.id, movie.id)

        custom = create_user_list(user.id, "Sci-Fi Gems", "My top picks", is_public=True)
        add_movie_to_list(user.id, custom.id, movie.id, note="Rewatch soon")
        assert len(custom.items) == 1

        db.session.add(Watchlist(user_id=user.id, movie_id=movie.id))
        db.session.commit()
        csv_text = export_watchlist_csv(user.id)
        assert movie.title in csv_text

        remove_movie_from_list(user.id, custom.id, movie.id)
        delete_user_list(user.id, custom.id)
        remove_from_favorites(user.id, movie.id)
        with pytest.raises(NotFoundError):
            remove_from_favorites(user.id, movie.id)
