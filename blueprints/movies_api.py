"""Extended Movie Catalog, Autocomplete, Genres, Collections, and Similarity API blueprint."""

from flask import Blueprint, current_app, jsonify, request
from flask_login import current_user

from cache.http_cache import json_with_cache
from models import Movie
from services.catalog_service import (
    autocomplete_titles,
    batch_movie_rating_stats,
    get_genre_facets,
    get_similar_movies,
    list_collections_with_movies,
    search_and_filter_movies,
)
from services.error_service import ValidationError
from services.pagination import parse_page_params


movies_bp = Blueprint("movies_api", __name__, url_prefix="/api")


def _optional_int(name: str):
    raw = request.args.get(name)
    if raw is None or raw == "":
        return None
    try:
        return int(raw)
    except ValueError as exc:
        raise ValidationError(f"{name} must be an integer.") from exc


def _optional_float(name: str):
    raw = request.args.get(name)
    if raw is None or raw == "":
        return None
    try:
        return float(raw)
    except ValueError as exc:
        raise ValidationError(f"{name} must be a number.") from exc


@movies_bp.get("/v2/movies")
def api_v2_movies():
    """Paginated, multi-facet movie discovery endpoint."""
    page_params = parse_page_params(
        request.args,
        default_per_page=current_app.config.get("ITEMS_PER_PAGE", 12),
        max_per_page=current_app.config.get("MAX_ITEMS_PER_PAGE", 48),
    )
    rows, meta = search_and_filter_movies(
        q=request.args.get("q", ""),
        genre=request.args.get("genre", ""),
        year=_optional_int("year"),
        year_from=_optional_int("year_from"),
        year_to=_optional_int("year_to"),
        language=request.args.get("language", ""),
        min_rating=_optional_float("min_rating"),
        max_runtime=_optional_int("max_runtime"),
        sort=request.args.get("sort", "popularity"),
        page=page_params.page,
        per_page=page_params.per_page,
        user_id=current_user.id if current_user.is_authenticated else None,
    )
    agg, user_map = batch_movie_rating_stats(
        [m.id for m in rows],
        user_id=current_user.id if current_user.is_authenticated else None,
    )
    items = []
    for movie in rows:
        avg, count = agg.get(movie.id, (None, 0))
        items.append(
            movie.to_dict(
                user_rating=user_map.get(movie.id),
                average_user_rating=avg,
                rating_count=count,
            )
        )
    return jsonify({"items": items, **meta})


@movies_bp.get("/autocomplete")
def api_autocomplete():
    """Fast title/director autocomplete with typo-tolerant fuzzy fallback."""
    q = request.args.get("q", "")
    limit = _optional_int("limit") or 8
    return jsonify({"items": autocomplete_titles(q, limit=limit)})


@movies_bp.get("/genres")
def api_genres():
    """Return catalog genres with counts and average ratings."""
    return json_with_cache({"items": get_genre_facets()}, max_age=300, public=True)


@movies_bp.get("/collections")
def api_collections():
    """Return curated editorial collections with their movies."""
    return json_with_cache({"items": list_collections_with_movies()}, max_age=300, public=True)


@movies_bp.get("/popular")
def api_popular():
    """Return most popular movies ordered deterministically."""
    limit = max(1, min(_optional_int("limit") or 12, 48))
    movies = (
        Movie.query.order_by(Movie.popularity.desc(), Movie.rating.desc(), Movie.id.asc())
        .limit(limit)
        .all()
    )
    return json_with_cache({"items": [m.to_dict() for m in movies]}, max_age=120, public=True)


@movies_bp.get("/movies/<int:movie_id>/similar")
def api_similar_movies(movie_id: int):
    """Return content-similar movies computed via TF-IDF cosine similarity."""
    limit = _optional_int("limit") or 6
    similar = get_similar_movies(movie_id, limit=limit)
    return jsonify({"items": [m.to_dict() for m in similar]})
