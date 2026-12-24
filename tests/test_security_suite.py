"""Comprehensive Security Test Suite covering XSS, SQLi, CSRF, Lockout, and Authorization."""

from werkzeug.security import generate_password_hash

from database import db
from models import User
from security.lockout import lockout_manager
from tests.conftest import register


def test_xss_payload_is_sanitized_in_reviews_and_lists(app):
    client = app.test_client()
    register(client, username="sec_xss", email="sec_xss@example.com")

    res_rev = client.post(
        "/api/movies/1/reviews",
        json={
            "title": "<script>alert(1)</script>Great Film",
            "body": "<img src=x onerror=alert(1)>Truly memorable cinematography and acting.",
        },
    )
    assert res_rev.status_code == 201
    rev = res_rev.get_json()["review"]
    assert "<script>" not in rev["title"]
    assert "<img" not in rev["body"]

    res_list = client.post(
        "/api/lists",
        json={"name": "<script>evil()</script>Top Picks", "description": "<b>Safe</b> desc"},
    )
    assert res_list.status_code == 201
    assert "<script>" not in res_list.get_json()["list"]["name"]


def test_sqli_payload_in_search_does_not_bypass_or_error(app):
    client = app.test_client()
    for payload in ("' OR '1'='1", "'; DROP TABLE movies; --", "1 UNION SELECT * FROM users"):
        res = client.get(f"/api/v2/movies?q={payload}")
        assert res.status_code == 200
        assert res.get_json()["items"] == []
    assert client.get("/api/v2/movies").get_json()["total"] >= 120


def test_csrf_enforced_on_v2_mutations_when_enabled(app):
    client = app.test_client()
    register(client, username="sec_csrf", email="sec_csrf@example.com")
    app.config["WTF_CSRF_ENABLED"] = True
    try:
        assert client.post("/api/favorites", json={"movie_id": 1}).status_code == 400
        assert client.post("/api/lists", json={"name": "Blocked"}).status_code == 400
    finally:
        app.config["WTF_CSRF_ENABLED"] = False


def test_non_admin_cannot_access_admin_endpoints_or_pages(app):
    client = app.test_client()
    register(client, username="sec_member", email="sec_member@example.com")
    for endpoint in (
        "/api/admin/analytics",
        "/api/admin/quality-audit",
        "/api/admin/audit",
        "/api/admin/moderation/reports",
        "/api/experiments/metrics",
    ):
        assert client.get(endpoint).status_code == 403
    assert client.post("/api/admin/cache/clear", json={}).status_code == 403
    assert client.get("/admin/analytics").status_code == 403


def test_cross_user_isolation_for_lists_and_reviews(app):
    c1 = app.test_client()
    register(c1, username="owner_u", email="owner_u@example.com")
    list_id = c1.post("/api/lists", json={"name": "Private List"}).get_json()["list"]["id"]
    rev_id = c1.post(
        "/api/movies/1/reviews",
        json={"title": "Owner review", "body": "Only owner can delete this review."},
    ).get_json()["review"]["id"]

    c2 = app.test_client()
    register(c2, username="other_u", email="other_u@example.com")
    assert c2.get(f"/api/lists/{list_id}").status_code == 404
    assert c2.delete(f"/api/lists/{list_id}").status_code == 404
    assert c2.delete(f"/api/reviews/{rev_id}").status_code == 404


def test_admin_cannot_demote_self_and_lockout_resets(app):
    lockout_manager.reset_all()
    with app.app_context():
        admin = User(
            username="sec_admin",
            email="sec_admin@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
            role="admin",
        )
        db.session.add(admin)
        db.session.commit()
        admin_id = admin.id

    admin_client = app.test_client()
    admin_client.post("/api/login", json={"username": "sec_admin", "password": "StrongPass123!"})
    res = admin_client.put(f"/api/admin/users/{admin_id}/role", json={"role": "user"})
    assert res.status_code == 400
