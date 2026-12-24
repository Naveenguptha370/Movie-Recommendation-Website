"""In-memory feature store for movie similarity graphs, genre co-occurrence, and director/cast networks."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field


@dataclass
class MovieFeatureRecord:
    """Normalized feature representation of a single Movie."""

    movie_id: int
    title: str
    genres: tuple[str, ...]
    director: str
    cast: tuple[str, ...]
    keywords: tuple[str, ...]
    decade: int | None
    runtime_bucket: str
    language: str
    quality_score: float


@dataclass
class CatalogFeatureStore:
    """Precomputed feature index and co-occurrence graphs for fast recommendation lookups."""

    records: dict[int, MovieFeatureRecord] = field(default_factory=dict)
    genre_cooccurrence: dict[str, Counter] = field(default_factory=lambda: defaultdict(Counter))
    director_movies: dict[str, list[int]] = field(default_factory=lambda: defaultdict(list))
    actor_movies: dict[str, list[int]] = field(default_factory=lambda: defaultdict(list))
    decade_movies: dict[int, list[int]] = field(default_factory=lambda: defaultdict(list))

    @staticmethod
    def _runtime_bucket(runtime: int | None) -> str:
        if not runtime:
            return "unknown"
        if runtime < 95:
            return "short"
        if runtime <= 135:
            return "standard"
        return "epic"

    def build(self, movies: list) -> "CatalogFeatureStore":
        """Build all feature indices from a list of Movie ORM objects."""
        self.records.clear()
        self.genre_cooccurrence.clear()
        self.director_movies.clear()
        self.actor_movies.clear()
        self.decade_movies.clear()

        for movie in movies:
            genres = tuple(str(g).strip() for g in (getattr(movie, "genre", None) or []) if str(g).strip())
            director = (getattr(movie, "director", None) or "").strip()
            cast = tuple(str(a).strip() for a in (getattr(movie, "cast_members", None) or [])[:8] if str(a).strip())
            keywords = tuple(str(k).strip().lower() for k in (getattr(movie, "keywords", None) or []) if str(k).strip())
            release_date = getattr(movie, "release_date", None)
            decade = (release_date.year // 10) * 10 if release_date else None
            runtime_bucket = self._runtime_bucket(getattr(movie, "runtime", None))
            language = (getattr(movie, "language", None) or "en").strip().lower()
            quality = round((float(getattr(movie, "rating", 0) or 0) / 10.0) * 0.7 + min(1.0, float(getattr(movie, "popularity", 0) or 0) / 100.0) * 0.3, 4)

            rec = MovieFeatureRecord(
                movie_id=movie.id,
                title=movie.title,
                genres=genres,
                director=director,
                cast=cast,
                keywords=keywords,
                decade=decade,
                runtime_bucket=runtime_bucket,
                language=language,
                quality_score=quality,
            )
            self.records[movie.id] = rec

            for i, g1 in enumerate(genres):
                for g2 in genres[i + 1 :]:
                    self.genre_cooccurrence[g1][g2] += 1
                    self.genre_cooccurrence[g2][g1] += 1

            if director:
                self.director_movies[director.lower()].append(movie.id)
            for actor in cast:
                self.actor_movies[actor.lower()].append(movie.id)
            if decade is not None:
                self.decade_movies[decade].append(movie.id)

        return self

    def related_genres(self, genre: str, top_k: int = 5) -> list[tuple[str, int]]:
        """Return genres that most frequently co-occur with the given genre."""
        counts = self.genre_cooccurrence.get(genre)
        if not counts:
            return []
        return counts.most_common(top_k)

    def filmography_for_director(self, director: str) -> list[int]:
        """Return movie IDs directed by the given director (case-insensitive)."""
        return list(self.director_movies.get((director or "").strip().lower(), []))

    def filmography_for_actor(self, actor: str) -> list[int]:
        """Return movie IDs featuring the given actor (case-insensitive)."""
        return list(self.actor_movies.get((actor or "").strip().lower(), []))

    def stats(self) -> dict:
        """Return summary statistics of the feature store."""
        return {
            "movies_indexed": len(self.records),
            "unique_directors": len(self.director_movies),
            "unique_actors": len(self.actor_movies),
            "decades_covered": sorted(self.decade_movies.keys()),
        }
