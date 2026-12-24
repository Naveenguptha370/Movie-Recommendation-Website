"""Tests for UserFavorite, UserList, and UserListItem models."""

import pytest
from flask import Flask
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from database import db
from models import Movie, User, UserFavorite, UserList, UserListItem


def _make_db_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db.init_app(app)
    with app.app_context():
        db.create_all()
    return app


def test_favorites_and_custom_lists_constraints():
    app = _make_db_app()
    with app.app_context():
        user = User(
            username="listmaker",
            email="list@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
        )
        movie = Movie(title="Test Cinema", genre=["Drama"], rating=8.2, popularity=50.0)
        db.session.add_all([user, movie])
        db.session.commit()

        fav = UserFavorite(user_id=user.id, movie_id=movie.id)
        db.session.add(fav)
        db.session.commit()
        assert fav.to_dict()["movie_id"] == movie.id

        # Duplicate favorite is rejected
        db.session.add(UserFavorite(user_id=user.id, movie_id=movie.id))
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()

        custom_list = UserList(
            user_id=user.id, name="Weekend Picks", description="Top picks", is_public=True
        )
        db.session.add(custom_list)
        db.session.commit()

        item = UserListItem(list_id=custom_list.id, movie_id=movie.id, position=1, note="Must watch")
        db.session.add(item)
        db.session.commit()
        assert custom_list.to_dict(include_items=True)["item_count"] == 1
        assert custom_list.items[0].note == "Must watch"
