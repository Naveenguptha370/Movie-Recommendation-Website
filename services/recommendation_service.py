from collections import defaultdict

from database import db
from models import Movie, UserPreference, UserRating, ViewingHistory, Watchlist


def recommend_movies(user, limit=10):
    limit = max(1, min(int(limit), 50))
    movies = Movie.query.all()
    if not movies:
        return []

    watched_ids = {
        movie_id
        for (movie_id,) in db.session.query(Watchlist.movie_id)
        .filter_by(user_id=user.id)
        .all()
    }
    rated_rows = UserRating.query.filter_by(user_id=user.id).all()
    rated_ids = {entry.movie_id for entry in rated_rows}
    genre_weights = defaultdict(float)
    preferences = UserPreference.query.filter_by(user_id=user.id).first()
    if preferences:
        for genre in preferences.favorite_genres or []:
            genre_weights[genre.casefold()] += 2.0

    for entry in rated_rows:
        weight = (entry.rating - 3) * 0.75
        if weight:
            for genre in entry.movie.genre or []:
                genre_weights[genre.casefold()] += weight
    for entry in Watchlist.query.filter_by(user_id=user.id).all():
        for genre in entry.movie.genre or []:
            genre_weights[genre.casefold()] += 0.5
    for entry in ViewingHistory.query.filter_by(user_id=user.id).all():
        for genre in entry.movie.genre or []:
            genre_weights[genre.casefold()] += 0.15

    max_popularity = max((movie.popularity or 0) for movie in movies) or 1
    scored = []
    for movie in movies:
        if movie.id in watched_ids or movie.id in rated_ids:
            continue
        genre_score = sum(
            max(0, genre_weights[genre.casefold()])
            for genre in (movie.genre or [])
        )
        popularity_score = (movie.popularity or 0) / max_popularity
        rating_score = (movie.rating or 0) / 10
        score = genre_score + (rating_score * 0.7) + (popularity_score * 0.35)
        if not genre_weights:
            score = popularity_score + (rating_score * 0.4)
        scored.append((score, movie.popularity or 0, movie.id, movie))

    scored.sort(key=lambda item: (-item[0], -item[1], item[2]))
    return [entry[3] for entry in scored[:limit]]
