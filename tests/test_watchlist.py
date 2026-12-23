from tests.conftest import register


def test_watchlist_is_private_and_prevents_duplicates(client):
    unauthorized = client.get("/api/watchlist")
    assert unauthorized.status_code == 401
    assert register(client).status_code == 201

    added = client.post("/api/watchlist", json={"movie_id": 1})
    duplicate = client.post("/api/watchlist", json={"movie_id": 1})
    assert added.status_code == 201
    assert duplicate.status_code == 409
    assert len(client.get("/api/watchlist").get_json()["items"]) == 1

    removed = client.delete(f"/api/watchlist/{added.get_json()['watchlist_id']}")
    assert removed.status_code == 200
    assert client.get("/api/watchlist").get_json()["items"] == []


def test_watchlist_rejects_invalid_or_missing_movies(client):
    register(client)
    assert client.post("/api/watchlist", json={"movie_id": "1"}).status_code == 400
    assert client.post("/api/watchlist", json={"movie_id": 99999}).status_code == 404
