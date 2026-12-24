"""Movie Reviews, Helpfulness Voting, and Moderation Reporting API blueprint."""

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from services.error_service import ValidationError
from services.review_service import (
    delete_movie_review,
    list_movie_reviews,
    report_review,
    upsert_movie_review,
    vote_review_helpful,
)


reviews_bp = Blueprint("reviews_api", __name__, url_prefix="/api")


def _json_body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("Request body must be a JSON object.")
    return data


@reviews_bp.get("/movies/<int:movie_id>/reviews")
def api_list_reviews(movie_id: int):
    include_hidden = current_user.is_authenticated and current_user.is_admin
    return jsonify({"items": list_movie_reviews(movie_id, include_hidden=include_hidden)})


@reviews_bp.post("/movies/<int:movie_id>/reviews")
@login_required
def api_upsert_review(movie_id: int):
    data = _json_body()
    review, created = upsert_movie_review(
        user_id=current_user.id,
        movie_id=movie_id,
        title=data.get("title", ""),
        body=data.get("body", ""),
        contains_spoilers=bool(data.get("contains_spoilers", False)),
    )
    return jsonify({"review": review.to_dict(), "created": created}), (201 if created else 200)


@reviews_bp.delete("/reviews/<int:review_id>")
@login_required
def api_delete_review(review_id: int):
    delete_movie_review(current_user.id, review_id, is_admin=current_user.is_admin)
    return jsonify({"message": "Review deleted."})


@reviews_bp.post("/reviews/<int:review_id>/vote")
@login_required
def api_vote_review(review_id: int):
    data = _json_body()
    is_helpful = bool(data.get("is_helpful", True))
    review = vote_review_helpful(current_user.id, review_id, is_helpful=is_helpful)
    return jsonify({"review": review.to_dict()})


@reviews_bp.post("/reviews/<int:review_id>/report")
@login_required
def api_report_review(review_id: int):
    data = _json_body()
    report = report_review(current_user.id, review_id, reason=data.get("reason", ""))
    return jsonify({"report_id": report.id, "status": report.status}), 201
