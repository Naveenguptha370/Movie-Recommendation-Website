"""End-to-end integration tests verifying all Phase 6 blueprints wired in create_app()."""

from tests.conftest import register


def test_full_v2_platform_workflow(client):
    register(client, username="e2e_user", email="e2e@example.com")

    assert client.get("/api/v2/movies?per_page=4").status_code == 200
    assert client.get("/api/autocomplete?q=Inception").status_code == 200
    assert client.get("/api/genres").status_code == 200
    assert client.get("/api/collections").status_code == 200
    assert client.get("/api/popular").status_code == 200
    assert client.get("/api/movies/1/similar").status_code == 200

    assert client.post("/api/favorites", json={"movie_id": 1}).status_code == 201
    assert client.post("/api/movies/1/reviews", json={
        "title": "Great film",
        "body": "Really enjoyed the cinematography and pacing.",
    }).status_code == 201

    assert client.get("/api/v2/recommendations?limit=5").status_code == 200
    assert client.get("/api/recommendations/history").status_code == 200
    assert client.get("/api/profile/taste").status_code == 200
    assert client.get("/api/profile/export").status_code == 200
    assert client.get("/api/notifications").status_code == 200
