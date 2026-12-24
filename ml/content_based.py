"""Multi-signal content-based recommendation engine with explainability."""

from collections import defaultdict

from ml.tfidf import TfidfSimilarityIndex


class ContentBasedRecommender:
    """Scores candidate movies using TF-IDF similarity, genre, director, cast, and era affinity."""

    def __init__(self, tfidf_index: TfidfSimilarityIndex | None = None):
        self.tfidf_index = tfidf_index

    def build_user_profile(
        self,
        favorite_genres: list[str],
        ratings: list[tuple[object, int]],
        watchlist_movies: list,
        favorite_movies: list,
        viewed_movies: list,
    ) -> dict:
        """Construct a weighted preference profile from explicit and implicit user signals."""
        genre_weights: dict[str, float] = defaultdict(float)
        director_weights: dict[str, float] = defaultdict(float)
        cast_weights: dict[str, float] = defaultdict(float)
        positive_movie_weights: dict[int, float] = {}
        preferred_decades: dict[int, float] = defaultdict(float)

        for genre in favorite_genres or []:
            genre_weights[str(genre).strip().lower()] += 2.2

        for movie, score in ratings:
            delta = (score - 3.0) * 0.85
            if delta > 0:
                positive_movie_weights[movie.id] = max(
                    positive_movie_weights.get(movie.id, 0.0), delta
                )
            for genre in movie.genre or []:
                genre_weights[str(genre).strip().lower()] += delta
            if movie.director:
                director_weights[movie.director.strip().lower()] += delta * 0.8
            for actor in (movie.cast_members or [])[:4]:
                cast_weights[str(actor).strip().lower()] += delta * 0.4
            if movie.release_date and delta > 0:
                decade = (movie.release_date.year // 10) * 10
                preferred_decades[decade] += delta

        for movie in favorite_movies:
            positive_movie_weights[movie.id] = max(
                positive_movie_weights.get(movie.id, 0.0), 1.6
            )
            for genre in movie.genre or []:
                genre_weights[str(genre).strip().lower()] += 1.1
            if movie.director:
                director_weights[movie.director.strip().lower()] += 0.9

        for movie in watchlist_movies:
            positive_movie_weights.setdefault(movie.id, 0.7)
            for genre in movie.genre or []:
                genre_weights[str(genre).strip().lower()] += 0.55

        for movie in viewed_movies:
            positive_movie_weights.setdefault(movie.id, 0.25)
            for genre in movie.genre or []:
                genre_weights[str(genre).strip().lower()] += 0.2

        return {
            "genre_weights": dict(genre_weights),
            "director_weights": dict(director_weights),
            "cast_weights": dict(cast_weights),
            "positive_movie_weights": positive_movie_weights,
            "preferred_decades": dict(preferred_decades),
        }

    def score_candidates(
        self,
        movies: list,
        profile: dict,
        exclude_ids: set[int] | None = None,
    ) -> list[dict]:
        """Score and rank candidate movies with human-readable reasons."""
        excluded = set(exclude_ids or set())
        tfidf = self.tfidf_index or TfidfSimilarityIndex().fit(movies)
        genre_w = profile["genre_weights"]
        dir_w = profile["director_weights"]
        cast_w = profile["cast_weights"]
        pos_movies = profile["positive_movie_weights"]
        decades = profile["preferred_decades"]

        results = []
        for movie in movies:
            if movie.id in excluded:
                continue
            g_score = sum(
                max(0.0, genre_w.get(str(g).strip().lower(), 0.0))
                for g in (movie.genre or [])
            )
            # Penalize genres the user explicitly rated poorly
            g_penalty = sum(
                min(0.0, genre_w.get(str(g).strip().lower(), 0.0))
                for g in (movie.genre or [])
            )
            d_score = (
                max(0.0, dir_w.get(movie.director.strip().lower(), 0.0))
                if movie.director
                else 0.0
            )
            c_score = sum(
                max(0.0, cast_w.get(str(a).strip().lower(), 0.0))
                for a in (movie.cast_members or [])[:5]
            )
            tfidf_score = tfidf.score_profile(pos_movies, movie.id) * 3.5
            era_score = 0.0
            if movie.release_date and decades:
                decade = (movie.release_date.year // 10) * 10
                era_score = min(0.5, decades.get(decade, 0.0) * 0.15)

            raw_score = g_score + (g_penalty * 0.6) + d_score + c_score + tfidf_score + era_score
            reasons = []
            matched_genres = [
                g for g in (movie.genre or []) if genre_w.get(str(g).strip().lower(), 0.0) > 0.5
            ]
            if matched_genres:
                reasons.append(f"Matches your interest in {', '.join(matched_genres[:2])}")
            if d_score > 0.5 and movie.director:
                reasons.append(f"Directed by {movie.director}")
            if tfidf_score > 0.4:
                reasons.append("Similar themes to films you liked")

            results.append(
                {
                    "movie": movie,
                    "score": max(0.0, raw_score),
                    "reasons": reasons,
                }
            )

        results.sort(key=lambda item: (-item["score"], -(item["movie"].popularity or 0), item["movie"].id))
        return results
