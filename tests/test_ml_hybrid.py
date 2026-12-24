"""Tests for HybridRecommender ensemble, MMR diversity, and explainability."""

from datetime import date
from types import SimpleNamespace

from ml.hybrid import HybridRecommender


def _movie(mid, title, genres, rating=8.0, popularity=70.0, overview="A film."):
    return SimpleNamespace(
        id=mid,
        title=title,
        genre=genres,
        director="Director",
        cast_members=["Actor"],
        keywords=[],
        tagline="",
        overview=overview,
        release_date=date(2020, 1, 1),
        rating=rating,
        popularity=popularity,
    )


def test_hybrid_recommender_combines_signals_and_excludes_seen():
    movies = [
        _movie(1, "Seen Sci-Fi", ["Science Fiction"], 8.5, 80.0, "Space exploration."),
        _movie(2, "New Sci-Fi", ["Science Fiction", "Drama"], 8.4, 78.0, "Space mission."),
        _movie(3, "Comedy Night", ["Comedy"], 7.5, 72.0, "Funny party."),
        _movie(4, "Action Hit", ["Action"], 7.8, 75.0, "Car chase."),
    ]
    triples = [
        (10, 1, 5),
        (11, 1, 5), (11, 2, 5), (11, 3, 2),
        (12, 1, 2), (12, 3, 5),
    ]
    engine = HybridRecommender()
    recs = engine.recommend(
        user_id=10,
        movies=movies,
        favorite_genres=["Science Fiction"],
        user_ratings=[(movies[0], 5)],
        watchlist_movies=[],
        favorite_movies=[],
        viewed_movies=[],
        all_rating_triples=triples,
        exclude_ids={1},
        limit=3,
    )
    rec_ids = [r["movie"].id for r in recs]
    assert 1 not in rec_ids
    assert rec_ids[0] == 2
    assert recs[0]["explanation"]
    assert "content" in recs[0]["signals"]
