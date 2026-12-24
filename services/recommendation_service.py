"""Recommendation service integrating HybridRecommender, caching, telemetry, and feedback."""

from cache.query_cache import (
    get_cached_recommendations,
    invalidate_user_recommendations,
    set_cached_recommendations,
)
from database import db
from ml.hybrid import HybridRecommender, HybridWeights
from models import (
    Movie,
    RecommendationFeedback,
    RecommendationLog,
    UserFavorite,
    UserPreference,
    UserRating,
    ViewingHistory,
    Watchlist,
)
from services.error_service import NotFoundError, ValidationError


VALID_ALGORITHMS = {"hybrid", "content", "collaborative"}
VALID_FEEDBACK_ACTIONS = {"clicked", "saved", "liked", "dismissed", "watched"}


def recommend_movies_detailed(
    user,
    limit: int = 10,
    algorithm: str = "hybrid",
    log_results: bool = False,
) -> list[dict]:
    """Generate personalized movie recommendations with scores, signals, and explanations."""
    limit = max(1, min(int(limit), 50))
    algo = algorithm if algorithm in VALID_ALGORITHMS else "hybrid"

    cached = get_cached_recommendations(user.id, algo=algo, limit=limit)
    if cached is not None and not log_results:
        return cached

    movies = Movie.query.all()
    if not movies:
        return []

    watchlist_rows = Watchlist.query.filter_by(user_id=user.id).all()
    favorite_rows = UserFavorite.query.filter_by(user_id=user.id).all()
    rating_rows = UserRating.query.filter_by(user_id=user.id).all()
    history_rows = (
        ViewingHistory.query.filter_by(user_id=user.id)
        .order_by(ViewingHistory.viewed_at.desc())
        .limit(40)
        .all()
    )
    dismissed_ids = {
        mid
        for (mid,) in db.session.query(RecommendationFeedback.movie_id)
        .filter_by(user_id=user.id, action="dismissed")
        .all()
    }

    watched_ids = {row.movie_id for row in watchlist_rows}
    rated_ids = {row.movie_id for row in rating_rows}
    exclude_ids = watched_ids | rated_ids | dismissed_ids

    preferences = UserPreference.query.filter_by(user_id=user.id).first()
    favorite_genres = (preferences.favorite_genres or []) if preferences else []

    all_rating_triples = [
        (r.user_id, r.movie_id, float(r.rating))
        for r in db.session.query(
            UserRating.user_id, UserRating.movie_id, UserRating.rating
        ).all()
    ]

    engine = HybridRecommender(HybridWeights())
    ranked = engine.recommend(
        user_id=user.id,
        movies=movies,
        favorite_genres=favorite_genres,
        user_ratings=[(row.movie, row.rating) for row in rating_rows if row.movie],
        watchlist_movies=[row.movie for row in watchlist_rows if row.movie],
        favorite_movies=[row.movie for row in favorite_rows if row.movie],
        viewed_movies=[row.movie for row in history_rows if row.movie],
        all_rating_triples=all_rating_triples,
        exclude_ids=exclude_ids,
        limit=limit,
        algorithm=algo,
    )

    if log_results and ranked:
        for idx, item in enumerate(ranked, start=1):
            db.session.add(
                RecommendationLog(
                    user_id=user.id,
                    movie_id=item["movie"].id,
                    algorithm=item["algorithm"],
                    score=item["score"],
                    rank_position=idx,
                    explanation=item["explanation"][:280],
                )
            )
        db.session.commit()

    set_cached_recommendations(user.id, ranked, algo=algo, limit=limit, ttl=180)
    return ranked


def recommend_movies(user, limit: int = 10) -> list[Movie]:
    """Legacy-compatible wrapper returning ranked Movie ORM objects."""
    detailed = recommend_movies_detailed(user, limit=limit, algorithm="hybrid", log_results=False)
    return [entry["movie"] for entry in detailed]


def record_recommendation_feedback(
    user_id: int, movie_id: int, action: str, algorithm: str = "hybrid"
) -> RecommendationFeedback:
    """Persist user feedback on a recommended movie and invalidate cache if dismissed."""
    if action not in VALID_FEEDBACK_ACTIONS:
        raise ValidationError(
            f"Feedback action must be one of: {', '.join(sorted(VALID_FEEDBACK_ACTIONS))}."
        )
    if db.session.get(Movie, movie_id) is None:
        raise NotFoundError("Movie not found.")
    entry = RecommendationFeedback(
        user_id=user_id,
        movie_id=movie_id,
        action=action,
        algorithm=algorithm[:40],
    )
    db.session.add(entry)
    db.session.commit()
    if action == "dismissed":
        invalidate_user_recommendations(user_id)
    return entry


def get_recommendation_history(user_id: int, limit: int = 30) -> list[dict]:
    """Return recent logged recommendations for a user."""
    limit = max(1, min(int(limit), 100))
    rows = (
        RecommendationLog.query.filter_by(user_id=user_id)
        .order_by(RecommendationLog.created_at.desc(), RecommendationLog.id.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            **row.to_dict(),
            "movie": row.movie.to_dict() if row.movie else None,
        }
        for row in rows
    ]
