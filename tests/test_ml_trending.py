"""Tests for Bayesian rating smoothing and trending velocity ranker."""

from ml.trending import bayesian_average, compute_trending_score


def test_bayesian_average_dampens_single_vote():
    low_sample = bayesian_average(rating_sum=5.0, rating_count=1, prior_mean=3.5, prior_weight=5.0)
    high_sample = bayesian_average(rating_sum=48.0, rating_count=10, prior_mean=3.5, prior_weight=5.0)
    assert high_sample > low_sample


def test_trending_score_rewards_recent_engagement():
    active = compute_trending_score(popularity=70.0, catalog_rating=8.0, recent_views=25, recent_saves=10, age_days=7)
    quiet = compute_trending_score(popularity=70.0, catalog_rating=8.0, recent_views=0, recent_saves=0, age_days=180)
    assert active > quiet
