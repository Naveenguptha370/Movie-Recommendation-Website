"""Tests for CatalogFeatureStore genre co-occurrence and filmography indices."""

from datetime import date
from types import SimpleNamespace

from ml.feature_store import CatalogFeatureStore


def test_catalog_feature_store_graphs():
    movies = [
        SimpleNamespace(
            id=1, title="A", genre=["Sci-Fi", "Drama"], director="Nolan",
            cast_members=["Actor 1"], keywords=["time"], release_date=date(2014, 1, 1),
            runtime=169, language="en", rating=8.5, popularity=90.0,
        ),
        SimpleNamespace(
            id=2, title="B", genre=["Sci-Fi", "Action"], director="Nolan",
            cast_members=["Actor 1", "Actor 2"], keywords=["dream"], release_date=date(2010, 1, 1),
            runtime=148, language="en", rating=8.4, popularity=91.0,
        ),
    ]
    store = CatalogFeatureStore().build(movies)
    assert store.stats()["movies_indexed"] == 2
    assert store.filmography_for_director("nolan") == [1, 2]
    assert store.filmography_for_actor("actor 1") == [1, 2]
    related = store.related_genres("Sci-Fi")
    assert len(related) == 2
