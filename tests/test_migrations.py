"""Tests verifying Alembic migrations upgrade cleanly to the full extended schema."""

from sqlalchemy import inspect

from app import create_app
from database import db


def test_alembic_upgrade_creates_all_extended_tables(tmp_path):
    db_file = tmp_path / "migrated.db"
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_file}",
            "WTF_CSRF_ENABLED": False,
        }
    )
    with app.app_context():
        inspector = inspect(db.engine)
        tables = set(inspector.get_table_names())
        expected = {
            "users",
            "movies",
            "watchlist",
            "user_ratings",
            "user_preferences",
            "viewing_history",
            "user_favorites",
            "user_lists",
            "user_list_items",
            "movie_reviews",
            "review_votes",
            "review_reports",
            "search_history",
            "recommendation_logs",
            "recommendation_feedback",
            "notifications",
            "audit_logs",
            "user_sessions",
            "collections",
            "collection_movies",
        }
        assert expected.issubset(tables)
        movie_cols = {col["name"] for col in inspector.get_columns("movies")}
        assert {"language", "tagline", "keywords", "maturity_rating"}.issubset(movie_cols)
