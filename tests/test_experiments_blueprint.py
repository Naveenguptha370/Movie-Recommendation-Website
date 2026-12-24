"""Tests for cold-start quiz, A/B experiment metrics, and collection export endpoints."""

from werkzeug.security import generate_password_hash

from blueprints.experiments_api import experiments_bp
from database import db
from models import User
from tests.conftest import register


def test_experiments_blueprint_quiz_variant_and_export(app):
    app.register_blueprint(experiments_bp)
    client = app.test_client()

    quiz = client.post(
        "/api/cold-start/quiz",
        json={"mood": "mind_bending", "era": "contemporary", "favorite_genres": ["Science Fiction"], "limit": 5},
    )
    assert quiz.status_code == 200
    assert len(quiz.get_json()["items"]) == 5

    csv_res = client.get("/api/export/collection/mind-bending-sci-fi.csv")
    assert csv_res.status_code == 200
    assert "Inception" in csv_res.get_data(as_text=True)

    md_res = client.get("/api/export/collection/mind-bending-sci-fi.md")
    assert md_res.status_code == 200
    assert "# Mind-Bending Sci-Fi" in md_res.get_data(as_text=True)

    register(client, username="exp_user", email="exp@example.com")
    assert client.get("/api/experiments/variant").status_code == 200
    assert client.get("/api/experiments/metrics").status_code == 403

    with app.app_context():
        db.session.add(
            User(
                username="exp_admin",
                email="exp_a@example.com",
                password_hash=generate_password_hash("StrongPass123!"),
                role="admin",
            )
        )
        db.session.commit()
    admin = app.test_client()
    admin.post("/api/login", json={"username": "exp_admin", "password": "StrongPass123!"})
    assert admin.get("/api/experiments/metrics").status_code == 200
