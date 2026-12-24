"""Platform, user dashboard, and recommendation engine analytics service."""

from collections import Counter
from datetime import datetime, timedelta, timezone

from sqlalchemy import func

from cache.cache_manager import cache_manager
from database import db
from ml.evaluator import catalog_coverage, intra_list_diversity
from models import (
    Movie,
    RecommendationFeedback,
    RecommendationLog,
    SearchHistory,
    User,
    UserFavorite,
    UserList,
    UserRating,
    ViewingHistory,
    Watchlist,
)
from models.reviews import MovieReview, ReviewReport
from services.recommendation_service import recommend_movies_detailed


def get_platform_overview_stats() -> dict:
    """Return high-level platform engagement and catalog statistics."""
    return {
        "users": User.query.count(),
        "movies": Movie.query.count(),
        "watchlist_entries": Watchlist.query.count(),
        "favorites": UserFavorite.query.count(),
        "custom_lists": UserList.query.count(),
        "ratings": UserRating.query.count(),
        "reviews": MovieReview.query.count(),
        "open_reports": ReviewReport.query.filter_by(status="open").count(),
        "views": ViewingHistory.query.count(),
        "recommendations_logged": RecommendationLog.query.count(),
        "cache": cache_manager.stats(),
    }


def get_recommendation_analytics(days: int = 30) -> dict:
    """Compute recommendation algorithm distribution, feedback conversion, and CTR."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=max(1, int(days)))
    logs = RecommendationLog.query.filter(RecommendationLog.created_at >= cutoff).all()
    feedback = RecommendationFeedback.query.filter(
        RecommendationFeedback.created_at >= cutoff
    ).all()

    algo_counts: Counter = Counter(entry.algorithm for entry in logs)
    action_counts: Counter = Counter(entry.action for entry in feedback)

    total_shown = len(logs)
    positive_actions = (
        action_counts.get("clicked", 0)
        + action_counts.get("saved", 0)
        + action_counts.get("liked", 0)
        + action_counts.get("watched", 0)
    )
    ctr = round((positive_actions / total_shown) * 100, 2) if total_shown else 0.0
    dismiss_rate = (
        round((action_counts.get("dismissed", 0) / total_shown) * 100, 2)
        if total_shown
        else 0.0
    )

    return {
        "window_days": days,
        "total_recommendations_logged": total_shown,
        "total_feedback_events": len(feedback),
        "engagement_rate_percent": ctr,
        "dismiss_rate_percent": dismiss_rate,
        "by_algorithm": dict(algo_counts),
        "by_action": dict(action_counts),
    }


def get_catalog_analytics() -> dict:
    """Return genre distribution, decade breakdown, and top-rated/most-saved movies."""
    movies = Movie.query.all()
    genre_counts: Counter = Counter()
    decade_counts: Counter = Counter()
    language_counts: Counter = Counter()

    for m in movies:
        for g in m.genre or []:
            genre_counts[g] += 1
        if m.release_date:
            decade = f"{(m.release_date.year // 10) * 10}s"
            decade_counts[decade] += 1
        language_counts[m.language or "en"] += 1

    top_saved_rows = (
        db.session.query(Movie.id, Movie.title, func.count(Watchlist.id).label("saves"))
        .join(Watchlist, Watchlist.movie_id == Movie.id)
        .group_by(Movie.id, Movie.title)
        .order_by(func.count(Watchlist.id).desc())
        .limit(8)
        .all()
    )

    top_searches = (
        db.session.query(SearchHistory.query, func.count(SearchHistory.id).label("hits"))
        .group_by(SearchHistory.query)
        .order_by(func.count(SearchHistory.id).desc())
        .limit(10)
        .all()
    )

    return {
        "total_movies": len(movies),
        "genres": [{"name": k, "count": v} for k, v in genre_counts.most_common()],
        "decades": [{"decade": k, "count": v} for k, v in sorted(decade_counts.items())],
        "languages": [{"language": k, "count": v} for k, v in language_counts.most_common(10)],
        "most_saved": [
            {"id": mid, "title": title, "saves": saves}
            for mid, title, saves in top_saved_rows
        ],
        "top_searches": [{"query": q, "count": c} for q, c in top_searches],
    }


def run_recommendation_quality_audit(sample_users_limit: int = 10, k: int = 10) -> dict:
    """Evaluate catalog coverage and intra-list diversity across active users."""
    users = User.query.limit(sample_users_limit).all()
    total_movies = Movie.query.count()
    if not users or total_movies == 0:
        return {"users_evaluated": 0, "coverage": 0.0, "avg_diversity": 0.0}

    all_rec_ids = []
    diversities = []
    for user in users:
        recs = recommend_movies_detailed(user, limit=k, algorithm="hybrid")
        rec_movies = [entry["movie"] for entry in recs]
        all_rec_ids.append([m.id for m in rec_movies])
        diversities.append(intra_list_diversity(rec_movies))

    return {
        "users_evaluated": len(users),
        "k": k,
        "coverage": round(catalog_coverage(all_rec_ids, total_movies), 4),
        "avg_diversity": round(sum(diversities) / len(diversities), 4) if diversities else 0.0,
    }
