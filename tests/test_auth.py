from werkzeug.security import check_password_hash

from database import db
from models import User
from tests.conftest import register


def test_registration_hashes_password_and_creates_preferences(app, client):
    response = register(client)
    assert response.status_code == 201
    user_data = response.get_json()["user"]
    with app.app_context():
        user = db.session.get(User, user_data["id"])
        assert user.preferences.favorite_genres == []
        assert user.password_hash != "StrongPassword123!"
        assert check_password_hash(user.password_hash, "StrongPassword123!")


def test_registration_validates_duplicates_and_password_length(client):
    assert register(client).status_code == 201
    duplicate = client.post(
        "/api/register",
        json={
            "username": "MOVIEFAN",
            "email": "other@example.com",
            "password": "StrongPassword123!",
        },
    )
    short_password = client.post(
        "/api/register",
        json={
            "username": "anotherfan",
            "email": "another@example.com",
            "password": "short",
        },
    )
    assert duplicate.status_code == 409
    assert short_password.status_code == 400


def test_login_returns_safe_error_for_wrong_password(client):
    register(client)
    client.post("/api/logout")
    response = client.post(
        "/api/login",
        json={"username": "moviefan", "password": "incorrect-password"},
    )
    assert response.status_code == 401
    assert "password_hash" not in response.get_json()


def test_private_routes_return_json_unauthorized(client):
    response = client.get("/api/watchlist")
    assert response.status_code == 401
    assert response.is_json


def test_csrf_blocks_mutations_without_a_token(app, client):
    app.config["WTF_CSRF_ENABLED"] = True
    response = client.post(
        "/api/register",
        json={
            "username": "moviefan",
            "email": "fan@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert response.status_code == 400
    assert "token" in response.get_json()["error"].lower()
