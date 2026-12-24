"""Movie reviews, helpfulness voting, and moderation reporting service."""

from database import db
from models import Movie
from models.reviews import MovieReview, ReviewReport, ReviewVote
from security.sanitizer import sanitize_plain_text
from services.error_service import ConflictError, NotFoundError, ValidationError


def list_movie_reviews(movie_id: int, include_hidden: bool = False) -> list[dict]:
    """List reviews for a movie ordered by helpfulness and recency."""
    if db.session.get(Movie, movie_id) is None:
        raise NotFoundError("Movie not found.")
    query = MovieReview.query.filter_by(movie_id=movie_id)
    if not include_hidden:
        query = query.filter_by(is_hidden=False)
    rows = query.order_by(
        MovieReview.helpful_count.desc(), MovieReview.created_at.desc()
    ).all()
    return [row.to_dict() for row in rows]


def upsert_movie_review(
    user_id: int,
    movie_id: int,
    title: str,
    body: str,
    contains_spoilers: bool = False,
) -> tuple[MovieReview, bool]:
    """Create or update the user's review for a movie. Returns (review, created)."""
    if db.session.get(Movie, movie_id) is None:
        raise NotFoundError("Movie not found.")
    clean_title = sanitize_plain_text(title, max_length=120)
    clean_body = sanitize_plain_text(body, max_length=4000, collapse_ws=False)
    if len(clean_title) < 3:
        raise ValidationError("Review title must be at least 3 characters.")
    if len(clean_body) < 15:
        raise ValidationError("Review body must be at least 15 characters.")

    review = MovieReview.query.filter_by(user_id=user_id, movie_id=movie_id).first()
    created = False
    if review is None:
        review = MovieReview(
            user_id=user_id,
            movie_id=movie_id,
            title=clean_title,
            body=clean_body,
            contains_spoilers=bool(contains_spoilers),
        )
        db.session.add(review)
        created = True
    else:
        review.title = clean_title
        review.body = clean_body
        review.contains_spoilers = bool(contains_spoilers)
    db.session.commit()
    return review, created


def delete_movie_review(user_id: int, review_id: int, is_admin: bool = False) -> None:
    """Delete a review owned by the user or by an administrator."""
    review = db.session.get(MovieReview, review_id)
    if review is None:
        raise NotFoundError("Review not found.")
    if review.user_id != user_id and not is_admin:
        raise NotFoundError("Review not found.")
    db.session.delete(review)
    db.session.commit()


def vote_review_helpful(user_id: int, review_id: int, is_helpful: bool = True) -> MovieReview:
    """Toggle or set a helpfulness vote on a review and recompute helpful_count."""
    review = db.session.get(MovieReview, review_id)
    if review is None:
        raise NotFoundError("Review not found.")
    vote = ReviewVote.query.filter_by(review_id=review_id, user_id=user_id).first()
    if vote is None:
        db.session.add(ReviewVote(review_id=review_id, user_id=user_id, is_helpful=bool(is_helpful)))
    else:
        vote.is_helpful = bool(is_helpful)
    db.session.flush()
    review.helpful_count = ReviewVote.query.filter_by(
        review_id=review_id, is_helpful=True
    ).count()
    db.session.commit()
    return review


def report_review(user_id: int, review_id: int, reason: str) -> ReviewReport:
    """Flag a review for moderator attention."""
    review = db.session.get(MovieReview, review_id)
    if review is None:
        raise NotFoundError("Review not found.")
    clean_reason = sanitize_plain_text(reason, max_length=200)
    if len(clean_reason) < 5:
        raise ValidationError("Please provide a brief reason (at least 5 characters).")
    if ReviewReport.query.filter_by(review_id=review_id, reporter_id=user_id).first():
        raise ConflictError("You have already reported this review.")
    report = ReviewReport(
        review_id=review_id,
        reporter_id=user_id,
        reason=clean_reason,
    )
    db.session.add(report)
    db.session.commit()
    return report
