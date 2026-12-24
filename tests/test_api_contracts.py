"""API contract tests verifying JSON envelopes, status codes, and headers across endpoints."""

from tests.conftest import register


def test_public_endpoints_contracts(client):
    health = client.get("/health")
    assert health.status_code == 200
    assert {"status", "service", "version", "timestamp"}.issubset(health.get_json().keys())
    assert "X-Request-ID" in health.headers
    assert health.headers["X-Content-Type-Options"] == "nosniff"

    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.get_json()["status"] == "ready"

    sys_info = client.get("/api/system/info")
    assert sys_info.status_code == 200
    assert "tmdb_configured" in sys_info.get_json()


def test_error_envelopes_consistent_across_400_401_404(client):
    r401 = client.get("/api/v2/recommendations")
    assert r401.status_code == 401
    assert "error" in r401.get_json()

    r400 = client.get("/api/v2/movies?sort=invalid_sort")
    assert r400.status_code == 400
    assert r400.get_json()["code"] == "validation_error"

    r404 = client.get("/api/movies/999999/similar")
    assert r404.status_code == 404
    assert r404.get_json()["code"] == "not_found"


def test_authenticated_endpoints_contracts(client):
    register(client, username="contract_u", email="contract@example.com")

    taste = client.get("/api/profile/taste")
    assert taste.status_code == 200
    assert {"counts", "average_rating", "rating_distribution", "top_genres", "estimated_watch_hours"}.issubset(
        taste.get_json().keys()
    )

    recs = client.get("/api/v2/recommendations?limit=4")
    assert recs.status_code == 200
    first = recs.get_json()["items"][0]
    assert {"score", "algorithm", "explanation", "reasons", "signals"}.issubset(
        first["recommendation"].keys()
    )
