"""Recommendations v2, History, Explainability, and Feedback API blueprint."""

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from services.catalog_service import batch_movie_rating_stats, get_similar_movies
from services.error_service import ValidationError
from services.recommendation_service import (
    get_recommendation_history,
    recommend_movies_detailed,
    record_recommendation_feedback,
)


recommendations_bp = Blueprint("recommendations_api", __name__, url_prefix="/api")


def _json_body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")
    return data


@recommendations_bp.get("/v2/recommendations")
@login_required
def api_v2_recommendations():
    """Return personalized recommendations with scores, explanations, and signal breakdowns."""
    raw_limit = request.args.get("limit", "10")
    try:
        limit = int(raw_limit)
    except ValueError as exc:
        raise ValidationError("limit must be an integer.") from exc
    if limit < 1 or limit > 50:
        raise ValidationError("limit must be between 1 and 50.")

    algorithm = request.args.get("algorithm", "hybrid").strip().lower()
    log_results = request.args.get("log", "true").lower() == "true"
    ranked = recommend_movies_detailed(
        current_user, limit=limit, algorithm=algorithm, log_results=log_results
    )
    movies = [entry["movie"] for entry in ranked]
    agg, user_map = batch_movie_rating_stats(
        [m.id for m in movies], user_id=current_user.id
    )
    items = []
    for entry in ranked:
        movie = entry["movie"]
        avg, count = agg.get(movie.id, (None, 0))
        payload = movie.to_dict(
            user_rating=user_map.get(movie.id),
            average_user_rating=avg,
            rating_count=count,
        )
        payload["recommendation"] = {
            "score": entry["score"],
            "algorithm": entry["algorithm"],
            "explanation": entry["explanation"],
            "reasons": entry["reasons"],
            "signals": entry["signals"],
        }
        items.append(payload)
    return jsonify({"items": items, "algorithm": algorithm})


@recommendations_bp.get("/recommendations/history")
@login_required
def api_recommendation_history():
    """Return the signed-in user's logged recommendation history."""
    raw_limit = request.args.get("limit", "30")
    try:
        limit = int(raw_limit)
    except ValueError as exc:
        raise ValidationError("limit must be an integer.") from exc
    return jsonify({"items": get_recommendation_history(current_user.id, limit=limit)})


@recommendations_bp.post("/recommendations/feedback")
@login_required
def api_recommendation_feedback():
    """Record user feedback (clicked, saved, liked, dismissed, watched) on a recommendation."""
    data = _json_body()
    movie_id = data.get("movie_id")
    if not isinstance(movie_id, int):
        raise ValidationError("movie_id must be an integer.")
    entry = record_recommendation_feedback(
        user_id=current_user.id,
        movie_id=movie_id,
        action=str(data.get("action", "")).strip().lower(),
        algorithm=str(data.get("algorithm", "hybrid")).strip().lower(),
    )
    return jsonify({"id": entry.id, "action": entry.action}), 201


@recommendations_bp.get("/recommendations/similar/<int:movie_id>")
def api_recommendations_similar(movie_id: int):
    """Return content-similar movies for a given movie ID."""
    similar = get_similar_movies(movie_id, limit=6)
    return jsonify({"items": [m.to_dict() for m in similar]})
