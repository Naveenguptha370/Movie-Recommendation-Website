"""Integration tests for Phase 1 foundation services wired into create_app."""


def test_foundation_headers_logging_health_and_profiler(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"
    assert "X-Request-ID" in res.headers
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"

    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.get_json()["database"]["status"] == "ok"
    assert int(ready.headers.get("X-DB-Queries", "0")) >= 1

    info = client.get("/api/system/info")
    assert info.status_code == 200
    assert info.get_json()["app"] == "CineMatch"
