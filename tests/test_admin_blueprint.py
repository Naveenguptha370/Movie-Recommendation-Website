"""Tests for admin_api blueprint endpoints."""

from werkzeug.security import generate_password_hash

from blueprints.admin_api import admin_bp
from database import db
from models import User
from tests.conftest import register


def test_admin_blueprint_analytics_bulk_audit_and_cache(app):
    app.register_blueprint(admin_bp)
    with app.app_context():
        admin = User(
            username="superadmin",
            email="superadmin@example.com",
            password_hash=generate_password_hash("StrongPass123!"),
            role="admin",
        )
        db.session.add(admin)
        db.session.commit()

    member_client = app.test_client()
    register(member_client, username="plain_m", email="plain_m@example.com")
    assert member_client.get("/api/admin/analytics").status_code == 403

    admin_client = app.test_client()
    assert admin_client.post(
        "/api/login", json={"username": "superadmin", "password": "StrongPass123!"}
    ).status_code == 200

    analytics = admin_client.get("/api/admin/analytics")
    assert analytics.status_code == 200
    assert analytics.get_json()["overview"]["movies"] >= 120

    bulk = admin_client.post(
        "/api/admin/movies/bulk",
        json={"movies": [{"title": "Bulk Test Film", "genres": ["Drama"], "rating": 7.7}]},
    )
    assert bulk.status_code == 201
    assert bulk.get_json()["created"] == 1

    audit = admin_client.get("/api/admin/audit?prefix=admin.")
    assert audit.status_code == 200
    assert len(audit.get_json()["items"]) >= 1

    assert admin_client.get("/api/admin/quality-audit").status_code == 200
    assert admin_client.post("/api/admin/cache/clear").status_code == 200
