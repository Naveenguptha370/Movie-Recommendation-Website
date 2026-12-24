"""Cold-Start Onboarding Quiz, A/B Experiment Metrics, and Collection Export API blueprint."""

from flask import Blueprint, Response, jsonify, request
from flask_login import current_user, login_required

from ml.cold_start import ColdStartQuizAnswers, recommend_cold_start
from models import Movie
from models.collections import Collection
from services.error_service import AuthorizationError, NotFoundError, ValidationError
from services.export_service import export_movies_as_csv, export_movies_as_markdown
from services.recommendation_ab_service import (
    assign_experiment_variant,
    compute_ab_experiment_metrics,
)


experiments_bp = Blueprint("experiments_api", __name__, url_prefix="/api")


@experiments_bp.post("/cold-start/quiz")
def api_cold_start_quiz():
    """Return personalized cold-start recommendations from an onboarding quiz."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")

    genres = data.get("favorite_genres", [])
    if not isinstance(genres, list):
        raise ValidationError("favorite_genres must be a list of strings.")

    answers = ColdStartQuizAnswers(
        mood=str(data.get("mood", "mind_bending")).strip().lower(),
        era=str(data.get("era", "any")).strip().lower(),
        pace=str(data.get("pace", "any")).strip().lower(),
        favorite_genres=tuple(str(g).strip() for g in genres if str(g).strip()),
        preferred_language=str(data.get("preferred_language", "")).strip().lower(),
    )
    limit = max(1, min(int(data.get("limit", 10)), 24))
    movies = Movie.query.all()
    ranked = recommend_cold_start(movies, answers, limit=limit)
    return jsonify(
        {
            "items": [
                {
                    **entry["movie"].to_dict(),
                    "quiz_score": entry["score"],
                    "reasons": entry["reasons"],
                }
                for entry in ranked
            ]
        }
    )


@experiments_bp.get("/experiments/variant")
@login_required
def api_experiment_variant():
    """Return the signed-in user's assigned A/B recommendation algorithm arm."""
    return jsonify({"algorithm": assign_experiment_variant(current_user.id)})


@experiments_bp.get("/experiments/metrics")
@login_required
def api_experiment_metrics():
    """Return A/B conversion lift metrics for administrators."""
    if not current_user.is_admin:
        raise AuthorizationError("Administrator access is required.")
    return jsonify(compute_ab_experiment_metrics())


@experiments_bp.get("/export/collection/<slug>.<fmt>")
def api_export_collection(slug: str, fmt: str):
    """Export a curated collection as CSV or Markdown."""
    collection = Collection.query.filter_by(slug=slug).first()
    if not collection:
        raise NotFoundError("Collection not found.")
    ordered = sorted(collection.movies, key=lambda entry: entry.display_order)
    movies = [entry.movie for entry in ordered if entry.movie]
    if fmt == "csv":
        return Response(
            export_movies_as_csv(movies),
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment; filename={slug}.csv"},
        )
    if fmt == "md":
        return Response(
            export_movies_as_markdown(collection.title, collection.description, movies),
            mimetype="text/markdown",
            headers={"Content-Disposition": f"attachment; filename={slug}.md"},
        )
    raise ValidationError("Format must be 'csv' or 'md'.")
