import pytest

from app import create_app
from database import db
from seed_data import seed_movies


@pytest.fixture
def app():
    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-only-secret",
            "SQLALCHEMY_DATABASE_URI": "sqlite://",
            "WTF_CSRF_ENABLED": False,
        }
    )
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_movies()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def register(client, username="moviefan", email="fan@example.com"):
    return client.post(
        "/api/register",
        json={
            "username": username,
            "email": email,
            "password": "StrongPassword123!",
        },
    )
