"""Administrative management service for bulk catalog ops, moderation, and user roles."""

from cache.query_cache import invalidate_catalog_caches
from database import db
from models import Movie, User
from models.reviews import MovieReview, ReviewReport
from security.audit import record_audit_event
from security.validators import (
    validate_iso_date,
    validate_language_code,
    validate_optional_url,
    validate_string_list,
)
from services.error_service import NotFoundError, ValidationError


def bulk_import_movies(records: list[dict], actor_id: int | None = None) -> dict:
    """Validate and upsert a batch of movie records into the local catalog."""
    if not isinstance(records, list) or not records:
        raise ValidationError("Provide a non-empty list of movie records.")
    if len(records) > 200:
        raise ValidationError("Bulk import is limited to 200 movies per request.")

    existing_by_title = {
        m.title.lower(): m for m in Movie.query.all()
    }
    created = 0
    updated = 0

    for idx, item in enumerate(records):
        if not isinstance(item, dict):
            raise ValidationError(f"Record at index {idx} must be a JSON object.")
        title = str(item.get("title") or "").strip()
        if not title:
            raise ValidationError(f"Record at index {idx} is missing a title.")

        movie = existing_by_title.get(title.lower())
        if movie is None:
            movie = Movie(title=title)
            db.session.add(movie)
            existing_by_title[title.lower()] = movie
            created += 1
        else:
            updated += 1

        if "overview" in item:
            movie.overview = str(item["overview"] or "").strip()
        if "director" in item:
            movie.director = str(item["director"] or "").strip()
        if "tagline" in item:
            movie.tagline = str(item["tagline"] or "").strip()[:280]
        if "poster_url" in item:
            movie.poster_url = validate_optional_url(item["poster_url"], "poster_url")
        if "backdrop_url" in item:
            movie.backdrop_url = validate_optional_url(item["backdrop_url"], "backdrop_url")
        if "trailer_url" in item:
            movie.trailer_url = validate_optional_url(item["trailer_url"], "trailer_url")
        if "release_date" in item:
            movie.release_date = validate_iso_date(item["release_date"], "release_date")
        if "language" in item:
            movie.language = validate_language_code(item["language"])
        if "genre" in item or "genres" in item:
            movie.genre = validate_string_list(item.get("genre", item.get("genres")), "genres")
        if "cast" in item or "cast_members" in item:
            movie.cast_members = validate_string_list(
                item.get("cast", item.get("cast_members")), "cast"
            )
        if "keywords" in item:
            movie.keywords = validate_string_list(item["keywords"], "keywords")
        if "rating" in item:
            movie.rating = max(0.0, min(10.0, float(item["rating"])))
        if "popularity" in item:
            movie.popularity = max(0.0, float(item["popularity"]))
        if "runtime" in item and item["runtime"] is not None:
            movie.runtime = max(1, int(item["runtime"]))

    db.session.commit()
    invalidate_catalog_caches()
    record_audit_event(
        "admin.movie.bulk_import",
        actor_id=actor_id,
        target_type="movie",
        metadata={"created": created, "updated": updated},
    )
    return {"created": created, "updated": updated}


def list_moderation_reports(status: str = "open") -> list[dict]:
    """List review moderation reports filtered by status."""
    query = ReviewReport.query
    if status in {"open", "resolved", "dismissed"}:
        query = query.filter_by(status=status)
    rows = query.order_by(ReviewReport.created_at.desc()).limit(100).all()
    return [
        {
            "id": r.id,
            "review_id": r.review_id,
            "review_title": r.review.title if r.review else None,
            "review_body": r.review.body if r.review else None,
            "review_hidden": r.review.is_hidden if r.review else False,
            "reporter_id": r.reporter_id,
            "reason": r.reason,
            "status": r.status,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


def resolve_moderation_report(
    report_id: int,
    action: str,
    actor_id: int | None = None,
) -> ReviewReport:
    """Resolve or dismiss a review report, optionally hiding the target review."""
    report = db.session.get(ReviewReport, report_id)
    if report is None:
        raise NotFoundError("Report not found.")
    if action not in {"hide_review", "dismiss", "restore_review"}:
        raise ValidationError("Action must be 'hide_review', 'dismiss', or 'restore_review'.")

    review = db.session.get(MovieReview, report.review_id)
    if action == "hide_review":
        if review:
            review.is_hidden = True
        report.status = "resolved"
    elif action == "restore_review":
        if review:
            review.is_hidden = False
        report.status = "resolved"
    else:
        report.status = "dismissed"

    db.session.commit()
    record_audit_event(
        f"admin.moderation.{action}",
        actor_id=actor_id,
        target_type="review",
        target_id=report.review_id,
    )
    return report


def update_user_role_safe(target_user_id: int, new_role: str, actor_id: int) -> User:
    """Change a user's role while preventing self-demotion."""
    if new_role not in {"user", "admin"}:
        raise ValidationError("Role must be 'user' or 'admin'.")
    if target_user_id == actor_id and new_role != "admin":
        raise ValidationError("You cannot demote your own administrator account.")
    user = db.session.get(User, target_user_id)
    if user is None:
        raise NotFoundError("User not found.")
    user.role = new_role
    db.session.commit()
    record_audit_event(
        "admin.user.role_change",
        actor_id=actor_id,
        target_type="user",
        target_id=user.id,
        metadata={"role": new_role},
    )
    return user
