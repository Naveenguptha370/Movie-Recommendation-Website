"""Advanced movie catalog search, filtering, autocomplete, and similarity service."""

from difflib import SequenceMatcher

from sqlalchemy import String, cast, extract, func, or_

from cache.query_cache import get_cached_catalog, set_cached_catalog
from database import db
from ml.tfidf import TfidfSimilarityIndex
from models import Movie, SearchHistory, UserRating
from models.collections import Collection
from security.sanitizer import sanitize_search_query
from services.error_service import NotFoundError, ValidationError
from services.pagination import paginate_query


def _genre_match_filter(genre_name: str):
    cleaned = genre_name.strip().lower()
    return func.lower(cast(Movie.genre, String)).like(f'%"{cleaned}"%')


def search_and_filter_movies(
    q: str = "",
    genre: str = "",
    year: int | None = None,
    year_from: int | None = None,
    year_to: int | None = None,
    language: str = "",
    min_rating: float | None = None,
    max_runtime: int | None = None,
    sort: str = "popularity",
    page: int = 1,
    per_page: int = 12,
    user_id: int | None = None,
) -> tuple[list[Movie], dict]:
    """Query the movie catalog with multi-facet filters, sorting, and pagination."""
    if year_from and year_to and year_from > year_to:
        raise ValidationError("year_from cannot be greater than year_to.")

    sort_map = {
        "popularity": (Movie.popularity.desc(), Movie.rating.desc(), Movie.id.asc()),
        "rating": (Movie.rating.desc(), Movie.popularity.desc(), Movie.id.asc()),
        "title": (func.lower(Movie.title).asc(), Movie.id.asc()),
        "newest": (Movie.release_date.desc().nullslast(), Movie.id.asc()),
    }
    if sort not in sort_map:
        raise ValidationError("Sort must be one of: popularity, rating, title, newest.")

    query = Movie.query
    clean_q = sanitize_search_query(q)
    if clean_q:
        like_term = f"%{clean_q}%"
        query = query.filter(
            or_(
                Movie.title.ilike(like_term),
                Movie.overview.ilike(like_term),
                Movie.director.ilike(like_term),
                cast(Movie.cast_members, String).ilike(like_term),
                cast(Movie.keywords, String).ilike(like_term),
            )
        )
    if genre:
        query = query.filter(_genre_match_filter(genre))
    if year is not None:
        query = query.filter(
            Movie.release_date.isnot(None),
            extract("year", Movie.release_date) == year,
        )
    if year_from is not None:
        query = query.filter(
            Movie.release_date.isnot(None),
            extract("year", Movie.release_date) >= year_from,
        )
    if year_to is not None:
        query = query.filter(
            Movie.release_date.isnot(None),
            extract("year", Movie.release_date) <= year_to,
        )
    if language:
        query = query.filter(func.lower(Movie.language) == language.strip().lower())
    if min_rating is not None:
        query = query.filter(Movie.rating >= float(min_rating))
    if max_runtime is not None:
        query = query.filter(Movie.runtime.isnot(None), Movie.runtime <= int(max_runtime))

    query = query.order_by(*sort_map[sort])
    rows, meta = paginate_query(query, page=page, per_page=per_page)

    if clean_q and user_id is not None:
        db.session.add(
            SearchHistory(
                user_id=user_id,
                query=clean_q,
                result_count=meta["total"],
                filters_json={
                    "genre": genre or None,
                    "year": year,
                    "language": language or None,
                    "sort": sort,
                },
            )
        )
        db.session.commit()

    return rows, meta


def autocomplete_titles(prefix: str, limit: int = 8) -> list[dict]:
    """Return fast title/director autocomplete suggestions with fuzzy fallback."""
    clean = sanitize_search_query(prefix, max_length=60)
    if not clean:
        return []
    limit = max(1, min(int(limit), 20))

    exact_matches = (
        Movie.query.filter(Movie.title.ilike(f"%{clean}%"))
        .order_by(Movie.popularity.desc(), Movie.id.asc())
        .limit(limit)
        .all()
    )
    if len(exact_matches) >= limit:
        return [
            {
                "id": m.id,
                "title": m.title,
                "year": m.release_date.year if m.release_date else None,
                "rating": m.rating,
                "genre": (m.genre or [])[:2],
            }
            for m in exact_matches
        ]

    seen_ids = {m.id for m in exact_matches}
    results = list(exact_matches)
    if len(clean) >= 3:
        candidates = Movie.query.order_by(Movie.popularity.desc()).limit(250).all()
        fuzzy = []
        low = clean.lower()
        for movie in candidates:
            if movie.id in seen_ids:
                continue
            ratio = SequenceMatcher(None, low, movie.title.lower()).ratio()
            if ratio >= 0.55:
                fuzzy.append((ratio, movie))
        fuzzy.sort(key=lambda item: -item[0])
        for _, movie in fuzzy[: limit - len(results)]:
            results.append(movie)

    return [
        {
            "id": m.id,
            "title": m.title,
            "year": m.release_date.year if m.release_date else None,
            "rating": m.rating,
            "genre": (m.genre or [])[:2],
        }
        for m in results[:limit]
    ]


def get_similar_movies(movie_id: int, limit: int = 6) -> list[Movie]:
    """Find similar movies using TF-IDF content similarity."""
    target = db.session.get(Movie, movie_id)
    if target is None:
        raise NotFoundError("Movie not found.")
    limit = max(1, min(int(limit), 20))
    movies = Movie.query.all()
    index = TfidfSimilarityIndex().fit(movies)
    similar_pairs = index.most_similar(movie_id, top_k=limit)
    by_id = {m.id: m for m in movies}
    return [by_id[mid] for mid, _ in similar_pairs if mid in by_id]


def get_genre_facets() -> list[dict]:
    """Return all catalog genres with movie counts and average rating."""
    cached_val = get_cached_catalog("genre_facets")
    if cached_val is not None:
        return cached_val
    counts: dict[str, dict] = {}
    for movie in Movie.query.all():
        for g in movie.genre or []:
            entry = counts.setdefault(g, {"name": g, "count": 0, "rating_sum": 0.0})
            entry["count"] += 1
            entry["rating_sum"] += float(movie.rating or 0.0)
    facets = [
        {
            "name": data["name"],
            "count": data["count"],
            "avg_rating": round(data["rating_sum"] / data["count"], 2),
        }
        for data in counts.values()
    ]
    facets.sort(key=lambda item: (-item["count"], item["name"]))
    set_cached_catalog("genre_facets", facets, ttl=300)
    return facets


def list_collections_with_movies() -> list[dict]:
    """Return curated collections with their ordered movie summaries."""
    collections = Collection.query.order_by(Collection.is_featured.desc(), Collection.id.asc()).all()
    result = []
    for col in collections:
        ordered = sorted(col.movies, key=lambda entry: entry.display_order)
        data = col.to_dict()
        data["movies"] = [entry.movie.to_dict() for entry in ordered if entry.movie]
        result.append(data)
    return result


def batch_movie_rating_stats(movie_ids: list[int], user_id: int | None = None) -> tuple[dict, dict]:
    """Fetch community average/count and user ratings in two batched queries."""
    if not movie_ids:
        return {}, {}
    rows = (
        db.session.query(
            UserRating.movie_id,
            func.avg(UserRating.rating),
            func.count(UserRating.id),
        )
        .filter(UserRating.movie_id.in_(movie_ids))
        .group_by(UserRating.movie_id)
        .all()
    )
    agg = {mid: (round(float(avg), 2), count) for mid, avg, count in rows}
    user_map = {}
    if user_id is not None:
        user_map = {
            mid: r
            for mid, r in db.session.query(UserRating.movie_id, UserRating.rating)
            .filter(UserRating.user_id == user_id, UserRating.movie_id.in_(movie_ids))
            .all()
        }
    return agg, user_map
