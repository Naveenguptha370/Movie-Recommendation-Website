"""Tests for v2 HTML page routes and access control."""

from werkzeug.security import generate_password_hash

from database import db
from models import User
from tests.conftest import register


def test_v2_pages_access_and_rendering(app):
    anon = app.test_client()
    assert anon.get("/collections").status_code == 200
    assert anon.get("/api-docs").status_code == 200
    assert anon.get("/dashboard").status_code == 302
    assert anon.get("/lists").status_code == 302
    assert anon.get("/history").status_code == 302

    member = app.test_client()
    register(member, username="page_member", email="page_m@example.com")
    assert member.get("/dashboard").status_code == 200
    assert member.get("/lists").status_code == 200
    assert member.get("/history").status_code == 200
    assert member.get("/admin/analytics").status_code == 403

    with app.app_context():
        db.session.add(
            User(
                username="page_admin",
                email="page_a@example.com",
                password_hash=generate_password_hash("StrongPass123!"),
                role="admin",
            )
        )
        db.session.commit()
    admin = app.test_client()
    admin.post("/api/login", json={"username": "page_admin", "password": "StrongPass123!"})
    assert admin.get("/admin/analytics").status_code == 200
