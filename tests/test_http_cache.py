"""Tests for HTTP ETag and Cache-Control helpers."""

from flask import Flask

from cache.http_cache import compute_etag, json_with_cache


def test_json_with_cache_returns_etag_and_304():
    app = Flask(__name__)

    @app.get("/api/cached-feed")
    def feed():
        return json_with_cache({"items": [1, 2, 3]}, max_age=120, public=True)

    client = app.test_client()
    r1 = client.get("/api/cached-feed")
    assert r1.status_code == 200
    assert r1.headers["Cache-Control"] == "public, max-age=120"
    etag = r1.headers["ETag"]
    assert etag == compute_etag({"items": [1, 2, 3]})

    r2 = client.get("/api/cached-feed", headers={"If-None-Match": etag})
    assert r2.status_code == 304
