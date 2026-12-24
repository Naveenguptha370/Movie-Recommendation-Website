"""Curated editorial movie collection models."""

from sqlalchemy import Index, UniqueConstraint

from database import db
from models.user import utc_now


class Collection(db.Model):
    """Curated thematic movie collection (e.g., 'Mind-Bending Sci-Fi')."""

    __tablename__ = "collections"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), nullable=False, unique=True, index=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(500), nullable=False, default="")
    accent_color = db.Column(db.String(16), nullable=False, default="#e50914")
    is_featured = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    movies = db.relationship(
        "CollectionMovie", back_populates="collection", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "slug": self.slug,
            "title": self.title,
            "description": self.description,
            "accent_color": self.accent_color,
            "is_featured": self.is_featured,
            "movie_count": len(self.movies),
        }


class CollectionMovie(db.Model):
    """Ordered link between a Collection and a Movie."""

    __tablename__ = "collection_movies"

    id = db.Column(db.Integer, primary_key=True)
    collection_id = db.Column(
        db.Integer, db.ForeignKey("collections.id", ondelete="CASCADE"), nullable=False
    )
    movie_id = db.Column(
        db.Integer, db.ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    display_order = db.Column(db.Integer, nullable=False, default=0)

    collection = db.relationship("Collection", back_populates="movies")
    movie = db.relationship("Movie")

    __table_args__ = (
        UniqueConstraint("collection_id", "movie_id", name="uq_collection_movie"),
        Index("ix_collection_movies_order", "collection_id", "display_order"),
    )
