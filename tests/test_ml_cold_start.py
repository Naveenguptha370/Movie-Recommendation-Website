"""Tests for cold-start mood/era/pace quiz recommender."""

from datetime import date
from types import SimpleNamespace

from ml.cold_start import ColdStartQuizAnswers, recommend_cold_start


def test_cold_start_quiz_matches_mood_era_and_pace():
    movies = [
        SimpleNamespace(
            id=1, title="Arrival", genre=["Science Fiction", "Mystery"],
            release_date=date(2016, 1, 1), runtime=116, language="en", rating=8.0, popularity=75.0,
        ),
        SimpleNamespace(
            id=2, title="Old Comedy", genre=["Comedy"],
            release_date=date(1985, 1, 1), runtime=95, language="en", rating=7.5, popularity=60.0,
        ),
    ]
    answers = ColdStartQuizAnswers(
        mood="mind_bending",
        era="contemporary",
        pace="standard",
        favorite_genres=("Science Fiction",),
        preferred_language="en",
    )
    recs = recommend_cold_start(movies, answers, limit=2)
    assert recs[0]["movie"].id == 1
    assert recs[0]["score"] > recs[1]["score"]
