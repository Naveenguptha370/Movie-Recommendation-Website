"""Hybrid recommendation ensemble with MMR diversity re-ranking and explainability."""

from dataclasses import dataclass

from ml.collaborative import CollaborativeFilter
from ml.content_based import ContentBasedRecommender
from ml.matrix_factorization import MatrixFactorizationModel
from ml.tfidf import TfidfSimilarityIndex


@dataclass(frozen=True)
class HybridWeights:
    content: float = 0.40
    item_cf: float = 0.25
    user_cf: float = 0.15
    latent: float = 0.10
    popularity: float = 0.10
    diversity_lambda: float = 0.75


def _normalize_scores(raw: dict[int, float]) -> dict[int, float]:
    if not raw:
        return {}
    vals = list(raw.values())
    lo, hi = min(vals), max(vals)
    if hi <= lo:
        return {k: (1.0 if hi > 0 else 0.0) for k in raw}
    span = hi - lo
    return {k: (v - lo) / span for k, v in raw.items()}


def _jaccard_genres(movie_a, movie_b) -> float:
    ga = {str(g).lower() for g in (getattr(movie_a, "genre", None) or [])}
    gb = {str(g).lower() for g in (getattr(movie_b, "genre", None) or [])}
    if not ga or not gb:
        return 0.0
    return len(ga & gb) / len(ga | gb)


class HybridRecommender:
    """Combines Content-Based, Item-CF, User-CF, Matrix Factorization, and Popularity."""

    def __init__(self, weights: HybridWeights | None = None):
        self.weights = weights or HybridWeights()

    def recommend(
        self,
        user_id: int,
        movies: list,
        favorite_genres: list[str],
        user_ratings: list[tuple[object, int]],
        watchlist_movies: list,
        favorite_movies: list,
        viewed_movies: list,
        all_rating_triples: list[tuple[int, int, float]],
        exclude_ids: set[int] | None = None,
        limit: int = 10,
        algorithm: str = "hybrid",
    ) -> list[dict]:
        """Generate ranked, diversified, and explained movie recommendations."""
        if not movies:
            return []
        excluded = set(exclude_ids or set())
        candidates = [m for m in movies if m.id not in excluded]
        if not candidates:
            return []

        tfidf_index = TfidfSimilarityIndex().fit(movies)
        content_engine = ContentBasedRecommender(tfidf_index=tfidf_index)
        profile = content_engine.build_user_profile(
            favorite_genres=favorite_genres,
            ratings=user_ratings,
            watchlist_movies=watchlist_movies,
            favorite_movies=favorite_movies,
            viewed_movies=viewed_movies,
        )
        content_ranked = content_engine.score_candidates(
            movies, profile, exclude_ids=excluded
        )
        content_raw = {item["movie"].id: item["score"] for item in content_ranked}
        reasons_map = {item["movie"].id: item["reasons"] for item in content_ranked}

        cand_ids = [m.id for m in candidates]
        has_cf_data = len(all_rating_triples) >= 3 and len(user_ratings) >= 1
        item_cf_raw: dict[int, float] = {}
        user_cf_raw: dict[int, float] = {}
        latent_raw: dict[int, float] = {}

        if has_cf_data:
            cf = CollaborativeFilter().fit(all_rating_triples)
            item_cf_raw = cf.predict_item_based(user_id, cand_ids)
            user_cf_raw = cf.predict_user_based(user_id, cand_ids)
            if len(all_rating_triples) >= 6:
                mf = MatrixFactorizationModel(n_factors=8, n_epochs=20).fit(
                    all_rating_triples
                )
                latent_raw = {cid: mf.predict(user_id, cid) for cid in cand_ids}

        max_pop = max((m.popularity or 0.0) for m in movies) or 1.0
        pop_raw = {
            m.id: ((m.popularity or 0.0) / max_pop) * 0.65
            + ((m.rating or 0.0) / 10.0) * 0.35
            for m in candidates
        }

        c_norm = _normalize_scores(content_raw)
        i_norm = _normalize_scores(item_cf_raw)
        u_norm = _normalize_scores(user_cf_raw)
        l_norm = _normalize_scores(latent_raw)
        p_norm = _normalize_scores(pop_raw)

        has_personal_signal = bool(
            favorite_genres or user_ratings or watchlist_movies or favorite_movies or viewed_movies
        )

        scored = []
        for movie in candidates:
            mid = movie.id
            if algorithm == "content":
                score = c_norm.get(mid, 0.0) * 0.85 + p_norm.get(mid, 0.0) * 0.15
            elif algorithm == "collaborative" and has_cf_data:
                score = (
                    i_norm.get(mid, 0.0) * 0.50
                    + u_norm.get(mid, 0.0) * 0.30
                    + l_norm.get(mid, 0.0) * 0.20
                )
            elif not has_personal_signal:
                score = p_norm.get(mid, 0.0)
            else:
                w = self.weights
                score = (
                    w.content * c_norm.get(mid, 0.0)
                    + w.item_cf * i_norm.get(mid, 0.0)
                    + w.user_cf * u_norm.get(mid, 0.0)
                    + w.latent * l_norm.get(mid, 0.0)
                    + w.popularity * p_norm.get(mid, 0.0)
                )

            reasons = list(reasons_map.get(mid, []))
            if i_norm.get(mid, 0.0) > 0.6:
                reasons.append("Popular with viewers who liked similar films")
            if not reasons:
                reasons.append("Trending & highly rated in CineMatch")

            scored.append(
                {
                    "movie": movie,
                    "score": round(score, 4),
                    "algorithm": algorithm if has_personal_signal else "popularity_fallback",
                    "explanation": "; ".join(reasons[:2]),
                    "reasons": reasons[:3],
                    "signals": {
                        "content": round(c_norm.get(mid, 0.0), 3),
                        "item_cf": round(i_norm.get(mid, 0.0), 3),
                        "user_cf": round(u_norm.get(mid, 0.0), 3),
                        "latent": round(l_norm.get(mid, 0.0), 3),
                        "popularity": round(p_norm.get(mid, 0.0), 3),
                    },
                }
            )

        scored.sort(
            key=lambda item: (
                -item["score"],
                -(item["movie"].popularity or 0.0),
                item["movie"].id,
            )
        )
        return self._mmr_diversify(scored, limit=limit)

    def _mmr_diversify(self, ranked: list[dict], limit: int) -> list[dict]:
        """Apply Maximal Marginal Relevance to balance relevance with genre diversity."""
        if len(ranked) <= 2:
            return ranked[:limit]
        lam = max(0.3, min(1.0, self.weights.diversity_lambda))
        pool = list(ranked[: max(limit * 3, 25)])
        selected: list[dict] = []
        while pool and len(selected) < limit:
            if not selected:
                selected.append(pool.pop(0))
                continue
            best_idx = 0
            best_mmr = float("-inf")
            for idx, cand in enumerate(pool):
                max_sim = max(
                    _jaccard_genres(cand["movie"], prev["movie"])
                    for prev in selected
                )
                mmr_score = lam * cand["score"] - (1.0 - lam) * max_sim
                if mmr_score > best_mmr:
                    best_mmr = mmr_score
                    best_idx = idx
            selected.append(pool.pop(best_idx))
        return selected
