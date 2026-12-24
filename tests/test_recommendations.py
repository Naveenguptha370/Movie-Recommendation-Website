from database import db
from models import Movie, User, UserRating, Watchlist
from tests.conftest import register


def test_recommendations_use_preferences_and_exclude_saved_and_rated(app, client):
    register(client)
    with app.app_context():
        user = User.query.filter_by(username="moviefan").first()
        user.preferences.favorite_genres = ["Drama"]
        db.session.commit()
        dark_knight = Movie.query.filter_by(title="The Dark Knight").first()
        user.watchlist_entries.append(Watchlist(movie=dark_knight))
        user.ratings.append(UserRating(movie_id=1, rating=5))
        db.session.commit()
        watched_id = dark_knight.id

    response = client.get("/api/recommendations")
    assert response.status_code == 200
    movies = response.get_json()["items"]
    assert len(movies) <= 10
    assert all(item["id"] != watched_id and item["id"] != 1 for item in movies)
    assert "Drama" in movies[0]["genre"]


def test_preferences_are_editable_and_validate_genres(client):
    register(client)
    saved = client.put(
        "/api/profile",
        json={"favorite_genres": ["Drama", "Comedy"], "preferred_language": "en-US"},
    )
    assert saved.status_code == 200
    assert saved.get_json()["preferences"]["favorite_genres"] == ["Drama", "Comedy"]
    invalid = client.put("/api/profile", json={"favorite_genres": ["Drama", 12]})
    assert invalid.status_code == 400


def test_new_user_gets_popular_recommendations(client):
    register(client)
    items = client.get("/api/recommendations?limit=3").get_json()["items"]
    assert len(items) == 3
    assert all(item["popularity"] > 0 and item["rating"] > 0 for item in items)
    assert client.get("/api/recommendations?limit=invalid").status_code == 400
