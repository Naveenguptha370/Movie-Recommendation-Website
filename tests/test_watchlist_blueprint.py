"""Tests for favorites, custom lists, and CSV export blueprint endpoints."""

from blueprints.watchlist_api import watchlist_bp
from tests.conftest import register


def test_watchlist_blueprint_favorites_lists_and_export(app):
    app.register_blueprint(watchlist_bp)
    client = app.test_client()
    register(client, username="wl_bp_user", email="wl_bp@example.com")

    fav = client.post("/api/favorites", json={"movie_id": 1})
    assert fav.status_code == 201
    assert len(client.get("/api/favorites").get_json()["items"]) == 1

    lst = client.post("/api/lists", json={"name": "Weekend Marathon", "is_public": True})
    assert lst.status_code == 201
    list_id = lst.get_json()["list"]["id"]

    add_item = client.post(f"/api/lists/{list_id}/items", json={"movie_id": 1, "note": "First up"})
    assert add_item.status_code == 201

    detail = client.get(f"/api/lists/{list_id}")
    assert detail.status_code == 200
    assert detail.get_json()["list"]["item_count"] == 1

    client.post("/api/watchlist", json={"movie_id": 1})
    csv_res = client.get("/api/watchlist/export.csv")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.content_type
    assert "title,year,genres" in csv_res.get_data(as_text=True)

    assert client.delete(f"/api/lists/{list_id}/items/1").status_code == 200
    assert client.delete(f"/api/lists/{list_id}").status_code == 200
    assert client.delete("/api/favorites/1").status_code == 200
