"""Tests for multi-signal content-based recommendation engine."""

from datetime import date
from types import SimpleNamespace

from ml.content_based import ContentBasedRecommender


def _movie(mid, title, genres, director="Dir A", overview="A film.", year=2020):
    return SimpleNamespace(
        id=mid,
        title=title,
        genre=genres,
        director=director,
        cast_members=["Actor X"],
        keywords=[],
        tagline="",
        overview=overview,
        release_date=date(year, 1, 1),
        popularity=50.0,
        rating=8.0,
    )


def test_content_recommender_ranks_matching_genres_and_director_higher():
    liked = _movie(1, "Arrival", ["Science Fiction", "Drama"], "Denis Villeneuve", "Alien linguistics.")
    candidate_match = _movie(2, "Blade Runner 2049", ["Science Fiction", "Drama"], "Denis Villeneuve", "Futuristic blade runner.")
    candidate_other = _movie(3, "Funny Night", ["Comedy"], "Other Dir", "A party comedy.")

    rec = ContentBasedRecommender()
    profile = rec.build_user_profile(
        favorite_genres=["Science Fiction"],
        ratings=[(liked, 5)],
        watchlist_movies=[],
        favorite_movies=[],
        viewed_movies=[],
    )
    ranked = rec.score_candidates([liked, candidate_match, candidate_other], profile, exclude_ids={1})
    assert ranked[0]["movie"].id == 2
    assert ranked[0]["score"] > ranked[1]["score"]
    assert any("Science Fiction" in r for r in ranked[0]["reasons"])
