"""Performance & Query Efficiency Regression Tests."""

from cache.cache_manager import cache_manager
from database import db
from services.db_profiler import count_queries
from tests.conftest import register


def test_catalog_v2_uses_batched_queries_without_n_plus_1(app):
    client = app.test_client()
    with app.app_context():
        with count_queries(db.engine) as counter:
            res = client.get("/api/v2/movies?per_page=24&page=1")
            assert res.status_code == 200
            assert len(res.get_json()["items"]) == 24
        # Should be <= 4 queries (count + select movies + batch rating agg), never 24+
        assert counter["count"] <= 5


def test_etag_and_cache_manager_reduce_repeated_work(app):
    cache_manager.clear()
    client = app.test_client()
    r1 = client.get("/api/genres")
    assert r1.status_code == 200
    etag = r1.headers["ETag"]

    r2 = client.get("/api/genres", headers={"If-None-Match": etag})
    assert r2.status_code == 304

    r3 = client.get("/api/collections")
    assert r3.status_code == 200
    assert "ETag" in r3.headers


def test_recommendation_cache_hits_on_repeat_request(app):
    cache_manager.clear()
    client = app.test_client()
    register(client, username="perf_u", email="perf_u@example.com")
    client.put("/api/profile", json={"favorite_genres": ["Drama", "Thriller"]})

    r1 = client.get("/api/v2/recommendations?limit=10&log=false")
    assert r1.status_code == 200
    hits_before = cache_manager.stats()["hits"]

    r2 = client.get("/api/v2/recommendations?limit=10&log=false")
    assert r2.status_code == 200
    hits_after = cache_manager.stats()["hits"]
    assert hits_after > hits_before
