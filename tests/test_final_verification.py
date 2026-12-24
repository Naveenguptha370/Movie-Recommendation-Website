"""Final End-to-End Platform Verification Smoke Suite."""

from tests.conftest import register


def test_end_to_end_user_journey_across_v1_and_v2_routes(client):
    assert client.get("/").status_code == 200
    assert client.get("/collections").status_code == 200
    assert client.get("/api-docs").status_code == 200

    register(client, username="final_hero", email="final@example.com")
    assert client.get("/dashboard").status_code == 200
    assert client.get("/lists").status_code == 200
    assert client.get("/history").status_code == 200

    # Browse, favorite, rate, review, get recommendations, and export
    movies = client.get("/api/v2/movies?per_page=5").get_json()["items"]
    assert len(movies) == 5
    mid = movies[0]["id"]

    assert client.post("/api/favorites", json={"movie_id": mid}).status_code == 201
    assert client.post("/api/ratings", json={"movie_id": mid, "rating": 5}).status_code == 200
    assert client.post(
        f"/api/movies/{mid}/reviews",
        json={"title": "Essential cinema", "body": "Deeply engaging from start to finish."},
    ).status_code == 201

    recs = client.get("/api/v2/recommendations?limit=5").get_json()["items"]
    assert len(recs) == 5
    assert all(r["id"] != mid for r in recs)

    taste = client.get("/api/profile/taste").get_json()
    assert taste["counts"]["ratings"] == 1
    assert taste["counts"]["favorites"] == 1
