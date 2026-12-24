"""Tests for the expanded 120+ movie local catalog and curated collections."""

from app import create_app
from models import Movie
from models.collections import Collection


def test_expanded_local_catalog_and_collections_seeded(tmp_path):
    db_file = tmp_path / "catalog.db"
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_file}",
            "WTF_CSRF_ENABLED": False,
        }
    )
    with app.app_context():
        total_movies = Movie.query.count()
        assert total_movies >= 120
        titles = [m.title for m in Movie.query.all()]
        assert len(titles) == len(set(titles))
        assert Collection.query.count() >= 6
