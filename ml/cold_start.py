"""Cold-start onboarding quiz recommender for zero-history users."""

from dataclasses import dataclass


MOOD_GENRE_MAP = {
    "mind_bending": ["Science Fiction", "Mystery", "Thriller"],
    "feel_good": ["Comedy", "Family", "Animation", "Romance"],
    "adrenaline": ["Action", "Adventure", "Crime"],
    "emotional": ["Drama", "Romance", "Music"],
    "spooky": ["Horror", "Mystery", "Thriller"],
    "curious": ["Documentary", "History"],
}

ERA_RANGES = {
    "classic": (1900, 1989),
    "modern_classic": (1990, 2009),
    "contemporary": (2010, 2030),
    "any": (1900, 2030),
}

PACE_RUNTIMES = {
    "quick": (1, 105),
    "standard": (90, 145),
    "epic": (135, 400),
    "any": (1, 400),
}


@dataclass(frozen=True)
class ColdStartQuizAnswers:
    """Structured preferences from an onboarding quiz."""

    mood: str = "mind_bending"
    era: str = "any"
    pace: str = "any"
    favorite_genres: tuple[str, ...] = ()
    preferred_language: str = ""


def recommend_cold_start(
    movies: list,
    answers: ColdStartQuizAnswers,
    limit: int = 10,
) -> list[dict]:
    """Rank movies for a new user based on mood, era, pace, and explicit genre picks."""
    limit = max(1, min(int(limit), 30))
    mood_genres = {g.lower() for g in MOOD_GENRE_MAP.get(answers.mood, [])}
    explicit_genres = {g.strip().lower() for g in answers.favorite_genres if g.strip()}
    era_min, era_max = ERA_RANGES.get(answers.era, (1900, 2030))
    rt_min, rt_max = PACE_RUNTIMES.get(answers.pace, (1, 400))
    pref_lang = (answers.preferred_language or "").strip().lower()

    scored = []
    for movie in movies:
        movie_genres = {str(g).strip().lower() for g in (getattr(movie, "genre", None) or [])}
        score = 0.0
        reasons = []

        explicit_hits = movie_genres & explicit_genres
        if explicit_hits:
            score += len(explicit_hits) * 2.5
            reasons.append(f"Matches your selected genre ({', '.join(sorted(explicit_hits)[:2])})")

        mood_hits = movie_genres & mood_genres
        if mood_hits:
            score += len(mood_hits) * 1.6
            reasons.append(f"Fits your '{answers.mood.replace('_', ' ')}' mood")

        if movie.release_date and era_min <= movie.release_date.year <= era_max:
            score += 0.8
        elif movie.release_date and answers.era != "any":
            score -= 0.7

        if movie.runtime and rt_min <= movie.runtime <= rt_max:
            score += 0.6
        elif movie.runtime and answers.pace != "any":
            score -= 0.5

        if pref_lang and (getattr(movie, "language", "en") or "en").lower() == pref_lang:
            score += 0.7

        quality = ((movie.rating or 0.0) / 10.0) * 1.2 + ((movie.popularity or 0.0) / 100.0) * 0.6
        total_score = round(max(0.0, score + quality), 4)
        scored.append(
            {
                "movie": movie,
                "score": total_score,
                "reasons": reasons or ["Top-rated crowd favorite"],
            }
        )

    scored.sort(key=lambda item: (-item["score"], -(item["movie"].popularity or 0.0), item["movie"].id))
    return scored[:limit]
