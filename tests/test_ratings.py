from tests.conftest import register


def test_rating_create_update_and_average(client):
    register(client)
    first = client.post("/api/ratings", json={"movie_id": 1, "rating": 4})
    updated = client.post("/api/ratings", json={"movie_id": 1, "rating": 5})
    assert first.status_code == 200
    assert updated.get_json()["rating"] == 5
    aggregate = client.get("/api/ratings/1").get_json()
    assert aggregate == {"average": 5.0, "count": 1, "user_rating": 5}


def test_rating_validates_range_and_authentication(client):
    assert client.post("/api/ratings", json={"movie_id": 1, "rating": 5}).status_code == 401
    register(client)
    assert client.post("/api/ratings", json={"movie_id": 1, "rating": 6}).status_code == 400
    assert client.post("/api/ratings", json={"movie_id": 1.0, "rating": 3}).status_code == 400
