"""Tests for extended movies_api blueprint endpoints."""

from blueprints.movies_api import movies_bp


def test_movies_blueprint_v2_autocomplete_genres_collections_similar(app):
    app.register_blueprint(movies_bp)
    client = app.test_client()

    v2 = client.get("/api/v2/movies?genre=Drama&min_rating=8.0&per_page=5")
    assert v2.status_code == 200
    assert len(v2.get_json()["items"]) == 5

    ac = client.get("/api/autocomplete?q=Interstel")
    assert ac.status_code == 200
    assert any(item["title"] == "Interstellar" for item in ac.get_json()["items"])

    genres = client.get("/api/genres")
    assert genres.status_code == 200
    assert "ETag" in genres.headers

    cols = client.get("/api/collections")
    assert cols.status_code == 200
    assert len(cols.get_json()["items"]) >= 6

    pop = client.get("/api/popular?limit=4")
    assert pop.status_code == 200
    assert len(pop.get_json()["items"]) == 4

    sim = client.get("/api/movies/1/similar?limit=4")
    assert sim.status_code == 200
    assert len(sim.get_json()["items"]) == 4
