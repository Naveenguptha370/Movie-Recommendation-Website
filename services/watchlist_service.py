"""Watchlist, favorites, custom user lists, and CSV/JSON export service."""

import csv
import io

from cache.query_cache import invalidate_user_recommendations
from database import db
from models import Movie, UserFavorite, UserList, UserListItem, Watchlist
from security.sanitizer import sanitize_plain_text
from services.error_service import ConflictError, NotFoundError, ValidationError


def add_to_favorites(user_id: int, movie_id: int) -> UserFavorite:
    """Add a movie to the user's favorites list."""
    if db.session.get(Movie, movie_id) is None:
        raise NotFoundError("Movie not found.")
    existing = UserFavorite.query.filter_by(user_id=user_id, movie_id=movie_id).first()
    if existing:
        raise ConflictError("Movie is already in your favorites.")
    fav = UserFavorite(user_id=user_id, movie_id=movie_id)
    db.session.add(fav)
    db.session.commit()
    invalidate_user_recommendations(user_id)
    return fav


def remove_from_favorites(user_id: int, movie_id: int) -> None:
    """Remove a movie from the user's favorites."""
    fav = UserFavorite.query.filter_by(user_id=user_id, movie_id=movie_id).first()
    if not fav:
        raise NotFoundError("Favorite entry not found.")
    db.session.delete(fav)
    db.session.commit()
    invalidate_user_recommendations(user_id)


def list_favorites(user_id: int) -> list[dict]:
    """Return all favorited movies for a user ordered by most recently added."""
    rows = (
        UserFavorite.query.filter_by(user_id=user_id)
        .order_by(UserFavorite.created_at.desc(), UserFavorite.id.desc())
        .all()
    )
    return [
        {
            "id": row.id,
            "movie_id": row.movie_id,
            "created_at": row.created_at.isoformat(),
            "movie": row.movie.to_dict(),
        }
        for row in rows
        if row.movie
    ]


def create_user_list(user_id: int, name: str, description: str = "", is_public: bool = False) -> UserList:
    """Create a named custom movie list for a user."""
    clean_name = sanitize_plain_text(name, max_length=80)
    if not clean_name:
        raise ValidationError("List name is required.")
    clean_desc = sanitize_plain_text(description, max_length=500)
    if UserList.query.filter_by(user_id=user_id, name=clean_name).first():
        raise ConflictError("You already have a list with that name.")
    user_list = UserList(
        user_id=user_id,
        name=clean_name,
        description=clean_desc,
        is_public=bool(is_public),
    )
    db.session.add(user_list)
    db.session.commit()
    return user_list


def add_movie_to_list(user_id: int, list_id: int, movie_id: int, note: str = "") -> UserListItem:
    """Add a movie to an owned custom list."""
    user_list = UserList.query.filter_by(id=list_id, user_id=user_id).first()
    if not user_list:
        raise NotFoundError("List not found.")
    if db.session.get(Movie, movie_id) is None:
        raise NotFoundError("Movie not found.")
    if UserListItem.query.filter_by(list_id=list_id, movie_id=movie_id).first():
        raise ConflictError("Movie is already in this list.")
    next_pos = len(user_list.items) + 1
    item = UserListItem(
        list_id=list_id,
        movie_id=movie_id,
        position=next_pos,
        note=sanitize_plain_text(note, max_length=280),
    )
    db.session.add(item)
    db.session.commit()
    return item


def remove_movie_from_list(user_id: int, list_id: int, movie_id: int) -> None:
    """Remove a movie from an owned custom list."""
    user_list = UserList.query.filter_by(id=list_id, user_id=user_id).first()
    if not user_list:
        raise NotFoundError("List not found.")
    item = UserListItem.query.filter_by(list_id=list_id, movie_id=movie_id).first()
    if not item:
        raise NotFoundError("Movie is not in this list.")
    db.session.delete(item)
    db.session.commit()


def delete_user_list(user_id: int, list_id: int) -> None:
    """Delete an owned custom list."""
    user_list = UserList.query.filter_by(id=list_id, user_id=user_id).first()
    if not user_list:
        raise NotFoundError("List not found.")
    db.session.delete(user_list)
    db.session.commit()


def export_watchlist_csv(user_id: int) -> str:
    """Export the user's watchlist as RFC-4180 CSV text."""
    entries = (
        Watchlist.query.filter_by(user_id=user_id)
        .order_by(Watchlist.added_at.desc())
        .all()
    )
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["title", "year", "genres", "rating", "director", "added_at"])
    for entry in entries:
        m = entry.movie
        if not m:
            continue
        writer.writerow(
            [
                m.title,
                m.release_date.year if m.release_date else "",
                ", ".join(m.genre or []),
                m.rating,
                m.director,
                entry.added_at.isoformat(),
            ]
        )
    return buffer.getvalue()
