"""Time-decayed Bayesian & engagement-velocity trending ranker."""

import math


def bayesian_average(rating_sum: float, rating_count: int, prior_mean: float = 3.5, prior_weight: float = 5.0) -> float:
    """Compute a Bayesian smoothed rating that resists low-sample outliers."""
    return (rating_sum + prior_mean * prior_weight) / (rating_count + prior_weight)


def compute_trending_score(
    popularity: float,
    catalog_rating: float,
    recent_views: int = 0,
    recent_saves: int = 0,
    recent_ratings_count: int = 0,
    age_days: float = 30.0,
) -> float:
    """Combine catalog popularity, quality, and recent engagement velocity with time decay."""
    engagement = (recent_views * 1.0) + (recent_saves * 3.0) + (recent_ratings_count * 2.5)
    velocity = math.log1p(max(0.0, engagement))
    decay = 1.0 / math.pow(max(1.0, age_days) / 30.0 + 1.0, 0.35)
    base = (max(0.0, popularity) * 0.08) + (max(0.0, catalog_rating) * 0.6)
    return round((base + velocity * 2.2) * (0.5 + 0.5 * decay), 4)
