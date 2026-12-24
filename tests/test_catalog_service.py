"""Tests for advanced catalog search, autocomplete, genre facets, and TF-IDF similarity."""

from services.catalog_service import (
    autocomplete_titles,
    get_genre_facets,
    get_similar_movies,
    list_collections_with_movies,
    search_and_filter_movies,
)


def test_catalog_search_facets_autocomplete_and_similar(app):
    with app.app_context():
        rows, meta = search_and_filter_movies(
            genre="Science Fiction",
            min_rating=7.5,
            max_runtime=175,
            sort="rating",
            page=1,
            per_page=5,
        )
        assert meta["total"] >= 5
        assert len(rows) == 5

        suggestions = autocomplete_titles("Incept")
        assert any(item["title"] == "Inception" for item in suggestions)

        fuzzy = autocomplete_titles("Incepton")
        assert any(item["title"] == "Inception" for item in fuzzy)

        facets = get_genre_facets()
        assert any(f["name"] == "Drama" and f["count"] >= 10 for f in facets)

        inception = rows[0]
        similar = get_similar_movies(inception.id, limit=4)
        assert len(similar) == 4
        assert all(m.id != inception.id for m in similar)

        collections = list_collections_with_movies()
        assert len(collections) >= 6
