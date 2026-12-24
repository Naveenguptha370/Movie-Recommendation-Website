"""User engagement models: watchlists, favorites, custom lists, and ratings."""

from sqlalchemy import CheckConstraint, Index, UniqueConstraint

from database import db
from models.user import utc_now


class Watchlist(db.Model):
    __tablename__ = "watchlist"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    added_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="watchlist_entries")
    movie = db.relationship("Movie", back_populates="watchlist_entries")

    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_watchlist_user_movie"),
        Index("ix_watchlist_user_added", "user_id", "added_at"),
    )


class UserFavorite(db.Model):
    """User's explicitly favorited (hearted) movies."""

    __tablename__ = "user_favorites"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User")
    movie = db.relationship("Movie")

    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_favorite_user_movie"),
        Index("ix_favorites_user_created", "user_id", "created_at"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "movie_id": self.movie_id,
            "created_at": self.created_at.isoformat(),
        }


class UserList(db.Model):
    """User-curated custom movie lists (e.g., 'Rainy Day Classics')."""

    __tablename__ = "user_lists"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name = db.Column(db.String(80), nullable=False)
    description = db.Column(db.String(500), nullable=False, default="")
    is_public = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = db.Column(
        db.DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )

    user = db.relationship("User")
    items = db.relationship(
        "UserListItem", back_populates="user_list", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_user_list_name"),
        Index("ix_user_lists_user", "user_id"),
    )

    def to_dict(self, include_items: bool = False):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "description": self.description,
            "is_public": self.is_public,
            "item_count": len(self.items),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
        if include_items:
            data["items"] = [item.to_dict() for item in self.items]
        return data


class UserListItem(db.Model):
    """Membership entry linking a Movie to a UserList with optional notes."""

    __tablename__ = "user_list_items"

    id = db.Column(db.Integer, primary_key=True)
    list_id = db.Column(
        db.Integer, db.ForeignKey("user_lists.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    position = db.Column(db.Integer, nullable=False, default=0)
    note = db.Column(db.String(280), nullable=False, default="")
    added_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user_list = db.relationship("UserList", back_populates="items")
    movie = db.relationship("Movie")

    __table_args__ = (
        UniqueConstraint("list_id", "movie_id", name="uq_list_item_movie"),
        Index("ix_list_items_list_pos", "list_id", "position"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "list_id": self.list_id,
            "movie_id": self.movie_id,
            "position": self.position,
            "note": self.note,
            "added_at": self.added_at.isoformat(),
        }


class UserRating(db.Model):
    __tablename__ = "user_ratings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    rating = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="ratings")
    movie = db.relationship("Movie", back_populates="user_ratings")

    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_user_rating_user_movie"),
        CheckConstraint("rating >= 1 AND rating <= 5", name="ck_user_rating_range"),
        Index("ix_user_ratings_movie", "movie_id"),
    )
