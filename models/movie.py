"""Movie catalog models."""

from sqlalchemy import Index

from database import db
from models.user import utc_now


class Movie(db.Model):
    __tablename__ = "movies"

    id = db.Column(db.Integer, primary_key=True)
    tmdb_id = db.Column(db.Integer, nullable=True, unique=True, index=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    overview = db.Column(db.Text, nullable=False, default="")
    poster_url = db.Column(db.String(1024), nullable=False, default="")
    backdrop_url = db.Column(db.String(1024), nullable=False, default="")
    release_date = db.Column(db.Date, nullable=True, index=True)
    rating = db.Column(db.Float, nullable=False, default=0)
    popularity = db.Column(db.Float, nullable=False, default=0, index=True)
    runtime = db.Column(db.Integer, nullable=True)
    genre = db.Column(db.JSON, nullable=False, default=list)
    director = db.Column(db.String(255), nullable=False, default="")
    cast_members = db.Column(db.JSON, nullable=False, default=list)
    trailer_url = db.Column(db.String(1024), nullable=False, default="")
    language = db.Column(db.String(12), nullable=False, default="en", server_default="en", index=True)
    tagline = db.Column(db.String(280), nullable=False, default="", server_default="")
    keywords = db.Column(db.JSON, nullable=False, default=list)
    maturity_rating = db.Column(db.String(16), nullable=False, default="PG-13", server_default="PG-13")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=utc_now)

    watchlist_entries = db.relationship(
        "Watchlist", back_populates="movie", cascade="all, delete-orphan"
    )
    user_ratings = db.relationship(
        "UserRating", back_populates="movie", cascade="all, delete-orphan"
    )
    viewing_history = db.relationship(
        "ViewingHistory", back_populates="movie", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_movies_rating_popularity", "rating", "popularity"),
    )

    def to_dict(self, user_rating=None, average_user_rating=None, rating_count=None):
        return {
            "id": self.id,
            "tmdb_id": self.tmdb_id,
            "title": self.title,
            "overview": self.overview,
            "poster_url": self.poster_url,
            "backdrop_url": self.backdrop_url,
            "release_date": self.release_date.isoformat() if self.release_date else None,
            "year": self.release_date.year if self.release_date else None,
            "rating": self.rating,
            "popularity": self.popularity,
            "runtime": self.runtime,
            "genre": self.genre or [],
            "director": self.director,
            "cast": self.cast_members or [],
            "trailer_url": self.trailer_url,
            "language": self.language or "en",
            "tagline": self.tagline or "",
            "keywords": self.keywords or [],
            "maturity_rating": self.maturity_rating or "PG-13",
            "average_user_rating": average_user_rating,
            "rating_count": rating_count or 0,
            "user_rating": user_rating,
        }
