"""Tests for recommendations_api blueprint endpoints."""

from blueprints.recommendations_api import recommendations_bp
from tests.conftest import register


def test_recommendations_blueprint_v2_history_and_feedback(app):
    app.register_blueprint(recommendations_bp)
    client = app.test_client()
    register(client, username="rec_bp_user", email="rec_bp@example.com")

    client.put("/api/profile", json={"favorite_genres": ["Science Fiction", "Drama"]})
    v2 = client.get("/api/v2/recommendations?limit=5&algorithm=hybrid")
    assert v2.status_code == 200
    items = v2.get_json()["items"]
    assert len(items) == 5
    assert "explanation" in items[0]["recommendation"]
    assert "signals" in items[0]["recommendation"]

    hist = client.get("/api/recommendations/history?limit=10")
    assert hist.status_code == 200
    assert len(hist.get_json()["items"]) == 5

    fb = client.post(
        "/api/recommendations/feedback",
        json={"movie_id": items[0]["id"], "action": "dismissed", "algorithm": "hybrid"},
    )
    assert fb.status_code == 201

    v2_after = client.get("/api/v2/recommendations?limit=5&log=false")
    after_ids = [m["id"] for m in v2_after.get_json()["items"]]
    assert items[0]["id"] not in after_ids
