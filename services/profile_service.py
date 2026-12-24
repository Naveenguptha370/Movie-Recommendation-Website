"""User profile, taste breakdown, viewing/search history, and GDPR-style data export."""

from collections import Counter

from database import db
from models import (
    SearchHistory,
    User,
    UserFavorite,
    UserList,
    UserRating,
    ViewingHistory,
    Watchlist,
)


def get_user_taste_profile(user_id: int) -> dict:
    """Compute genre distribution, average rating, and activity counts for a user."""
    ratings = UserRating.query.filter_by(user_id=user_id).all()
    watchlist = Watchlist.query.filter_by(user_id=user_id).all()
    favorites = UserFavorite.query.filter_by(user_id=user_id).all()
    views = ViewingHistory.query.filter_by(user_id=user_id).all()

    genre_counts: Counter = Counter()
    for entry in ratings:
        if entry.movie and entry.rating >= 4:
            for g in entry.movie.genre or []:
                genre_counts[g] += 2
    for entry in favorites:
        if entry.movie:
            for g in entry.movie.genre or []:
                genre_counts[g] += 2
    for entry in watchlist:
        if entry.movie:
            for g in entry.movie.genre or []:
                genre_counts[g] += 1

    avg_rating = (
        round(sum(r.rating for r in ratings) / len(ratings), 2) if ratings else None
    )
    rating_distribution = {str(star): 0 for star in range(1, 6)}
    for entry in ratings:
        key = str(entry.rating)
        if key in rating_distribution:
            rating_distribution[key] += 1

    total_minutes = sum(
        (entry.movie.runtime or 0) for entry in ratings if entry.movie
    )
    return {
        "counts": {
            "ratings": len(ratings),
            "watchlist": len(watchlist),
            "favorites": len(favorites),
            "views": len(views),
            "lists": UserList.query.filter_by(user_id=user_id).count(),
        },
        "average_rating": avg_rating,
        "rating_distribution": rating_distribution,
        "top_genres": [
            {"genre": name, "weight": count}
            for name, count in genre_counts.most_common(8)
        ],
        "estimated_watch_hours": round(total_minutes / 60.0, 1),
    }


def get_viewing_history(user_id: int, limit: int = 24) -> list[dict]:
    """Return deduplicated recent viewing history entries for a user."""
    limit = max(1, min(int(limit), 100))
    rows = (
        ViewingHistory.query.filter_by(user_id=user_id)
        .order_by(ViewingHistory.viewed_at.desc(), ViewingHistory.id.desc())
        .limit(limit * 2)
        .all()
    )
    seen_movie_ids = set()
    items = []
    for row in rows:
        if not row.movie or row.movie_id in seen_movie_ids:
            continue
        seen_movie_ids.add(row.movie_id)
        items.append(
            {
                "id": row.id,
                "movie_id": row.movie_id,
                "viewed_at": row.viewed_at.isoformat(),
                "movie": row.movie.to_dict(),
            }
        )
        if len(items) >= limit:
            break
    return items


def clear_viewing_history(user_id: int) -> int:
    """Delete all viewing history records for a user and return the removed count."""
    deleted = ViewingHistory.query.filter_by(user_id=user_id).delete()
    db.session.commit()
    return deleted


def export_user_data(user: User) -> dict:
    """Build a complete portable JSON export of a user's CineMatch activity."""
    return {
        "account": user.to_dict(),
        "preferences": {
            "favorite_genres": user.preferences.favorite_genres if user.preferences else [],
            "preferred_language": user.preferences.preferred_language if user.preferences else "en",
        },
        "taste_profile": get_user_taste_profile(user.id),
        "watchlist": [
            {
                "movie_id": entry.movie_id,
                "title": entry.movie.title if entry.movie else None,
                "added_at": entry.added_at.isoformat(),
            }
            for entry in Watchlist.query.filter_by(user_id=user.id).all()
        ],
        "ratings": [
            {
                "movie_id": entry.movie_id,
                "title": entry.movie.title if entry.movie else None,
                "rating": entry.rating,
                "created_at": entry.created_at.isoformat(),
            }
            for entry in UserRating.query.filter_by(user_id=user.id).all()
        ],
        "recent_searches": [
            s.to_dict()
            for s in db.session.query(SearchHistory)
            .filter_by(user_id=user.id)
            .order_by(SearchHistory.searched_at.desc())
            .limit(25)
            .all()
        ],
    }
