from database import db
from models import User, UserPreference
from tests.conftest import register
from werkzeug.security import generate_password_hash


def test_admin_routes_require_role_and_allow_movie_management(app, client):
    register(client)
    denied = client.post("/api/admin/movies", json={"title": "Not allowed"})
    assert denied.status_code == 403
    client.post("/api/logout")

    with app.app_context():
        admin = User(
            username="siteadmin",
            email="admin@example.com",
            password_hash=generate_password_hash("AdminPassword123!"),
            role="admin",
            preferences=UserPreference(),
        )
        db.session.add(admin)
        db.session.commit()

    assert client.post(
        "/api/login",
        json={"username": "siteadmin", "password": "AdminPassword123!"},
    ).status_code == 200
    created = client.post(
        "/api/admin/movies",
        json={
            "title": "Admin Added Feature",
            "genre": ["Drama"],
            "release_date": "2024-01-01",
            "rating": 7.5,
        },
    )
    assert created.status_code == 201
    movie_id = created.get_json()["movie"]["id"]
    edited = client.put(
        f"/api/admin/movies/{movie_id}",
        json={"title": "Updated Feature", "overview": "An edited movie."},
    )
    assert edited.get_json()["movie"]["title"] == "Updated Feature"
    assert client.delete(f"/api/admin/movies/{movie_id}").status_code == 200
    assert client.get("/api/admin/stats").status_code == 200


def test_private_pages_render_for_signed_in_users(app, client):
    register(client)
    for path in ("/watchlist", "/recommendations", "/profile"):
        response = client.get(path)
        assert response.status_code == 200
        assert b"CineMatch" in response.data
    with app.app_context():
        user = User.query.filter_by(username="moviefan").first()
        user.role = "admin"
        db.session.commit()
    assert client.get("/admin").status_code == 200
