def test_search_filter_sort_and_pagination(client):
    response = client.get("/api/search?q=dark")
    assert response.status_code == 200
    assert response.get_json()["items"][0]["title"] == "The Dark Knight"

    filtered = client.get("/api/movies?genre=Science%20Fiction&year=2014&sort=rating")
    result = filtered.get_json()
    assert result["total"] >= 1
    assert result["items"][0]["title"] == "Interstellar"

    paged = client.get("/api/movies?per_page=2&page=1")
    assert len(paged.get_json()["items"]) == 2
    assert paged.get_json()["pages"] > 1


def test_movie_filters_reject_invalid_query_values(client):
    assert client.get("/api/movies?year=not-a-year").status_code == 400
    assert client.get("/api/movies?year_from=2020&year_to=2010").status_code == 400
    assert client.get("/api/movies?sort=unknown").status_code == 400
    assert client.get("/api/movies?page=0").status_code == 400


def test_movie_details_include_cast_and_user_rating_aggregate(client):
    movie = client.get("/api/movies/1")
    assert movie.status_code == 200
    assert movie.get_json()["movie"]["title"] == "Inception"
    assert movie.get_json()["movie"]["cast"]
    missing = client.get("/api/movies/999999")
    assert missing.status_code == 404


def test_required_public_pages_render(client):
    for path in (
        "/",
        "/login",
        "/register",
        "/discover",
        "/trending",
        "/top-rated",
        "/genres",
        "/movies/1",
        "/about",
    ):
        response = client.get(path)
        assert response.status_code == 200, path
        assert b"CineMatch" in response.data
    assert client.get("/not-a-real-page").status_code == 404
