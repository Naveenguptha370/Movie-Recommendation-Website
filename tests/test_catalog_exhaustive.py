"""Exhaustive catalog filtering, sorting, pagination, and collection integrity tests."""

import pytest


@pytest.mark.parametrize(
    "genre",
    [
        "Action",
        "Adventure",
        "Animation",
        "Comedy",
        "Crime",
        "Documentary",
        "Drama",
        "Family",
        "Fantasy",
        "History",
        "Horror",
        "Music",
        "Mystery",
        "Romance",
        "Science Fiction",
        "Thriller",
        "War",
        "Western",
    ],
)
def test_every_major_genre_returns_matching_movies(client, genre):
    res = client.get(f"/api/v2/movies?genre={genre}&per_page=10")
    assert res.status_code == 200
    data = res.get_json()
    assert data["total"] >= 1
    for movie in data["items"]:
        assert any(g.lower() == genre.lower() for g in movie["genre"])


@pytest.mark.parametrize("sort_key", ["popularity", "rating", "title", "newest"])
def test_all_sort_modes_produce_deterministic_order(client, sort_key):
    r1 = client.get(f"/api/v2/movies?sort={sort_key}&per_page=12&page=1")
    r2 = client.get(f"/api/v2/movies?sort={sort_key}&per_page=12&page=1")
    assert r1.status_code == 200
    assert [m["id"] for m in r1.get_json()["items"]] == [m["id"] for m in r2.get_json()["items"]]


@pytest.mark.parametrize("lang", ["en", "ja", "fr", "ko"])
def test_language_filter_returns_matching_language_films(client, lang):
    res = client.get(f"/api/v2/movies?language={lang}&per_page=10")
    assert res.status_code == 200
    data = res.get_json()
    assert data["total"] >= 1
    assert all(m["language"] == lang for m in data["items"])


def test_year_range_and_runtime_filters_bound_results(client):
    res = client.get("/api/v2/movies?year_from=1970&year_to=1999&max_runtime=120&min_rating=8.0")
    assert res.status_code == 200
    for movie in res.get_json()["items"]:
        assert 1970 <= movie["year"] <= 1999
        assert movie["runtime"] <= 120
        assert movie["rating"] >= 8.0


def test_pagination_pages_do_not_overlap(client):
    p1 = client.get("/api/v2/movies?per_page=15&page=1").get_json()
    p2 = client.get("/api/v2/movies?per_page=15&page=2").get_json()
    ids1 = {m["id"] for m in p1["items"]}
    ids2 = {m["id"] for m in p2["items"]}
    assert len(ids1) == 15
    assert len(ids2) == 15
    assert ids1.isdisjoint(ids2)
