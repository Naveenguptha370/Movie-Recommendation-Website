"""User-User and Item-Item Collaborative Filtering recommendation algorithms."""

import math
from collections import defaultdict


class CollaborativeFilter:
    """Memory-based collaborative filtering with cosine similarity and shrinkage."""

    def __init__(self, shrinkage: float = 5.0):
        self.shrinkage = shrinkage
        self.user_ratings: dict[int, dict[int, float]] = defaultdict(dict)
        self.item_ratings: dict[int, dict[int, float]] = defaultdict(dict)
        self.user_means: dict[int, float] = {}

    def fit(self, rating_triples: list[tuple[int, int, float]]) -> "CollaborativeFilter":
        """Ingest (user_id, movie_id, rating) triples."""
        self.user_ratings.clear()
        self.item_ratings.clear()
        self.user_means.clear()

        for user_id, movie_id, score in rating_triples:
            self.user_ratings[user_id][movie_id] = float(score)
            self.item_ratings[movie_id][user_id] = float(score)

        for user_id, ratings in self.user_ratings.items():
            self.user_means[user_id] = sum(ratings.values()) / len(ratings)
        return self

    def _cosine_with_shrinkage(
        self, vec_a: dict[int, float], vec_b: dict[int, float]
    ) -> float:
        common = set(vec_a.keys()) & set(vec_b.keys())
        n_common = len(common)
        if n_common == 0:
            return 0.0
        dot = sum(vec_a[k] * vec_b[k] for k in common)
        norm_a = math.sqrt(sum(v * v for v in vec_a.values()))
        norm_b = math.sqrt(sum(v * v for v in vec_b.values()))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        raw_sim = dot / (norm_a * norm_b)
        shrink_factor = n_common / (n_common + self.shrinkage)
        return raw_sim * shrink_factor

    def item_similarity(self, item_a: int, item_b: int) -> float:
        """Compute shrunk cosine similarity between two movies' rating vectors."""
        return self._cosine_with_shrinkage(
            self.item_ratings.get(item_a, {}),
            self.item_ratings.get(item_b, {}),
        )

    def user_similarity(self, user_a: int, user_b: int) -> float:
        """Compute mean-centered shrunk cosine similarity between two users."""
        ratings_a = self.user_ratings.get(user_a, {})
        ratings_b = self.user_ratings.get(user_b, {})
        if not ratings_a or not ratings_b:
            return 0.0
        mean_a = self.user_means.get(user_a, 3.0)
        mean_b = self.user_means.get(user_b, 3.0)
        centered_a = {m: r - mean_a for m, r in ratings_a.items()}
        centered_b = {m: r - mean_b for m, r in ratings_b.items()}
        return self._cosine_with_shrinkage(centered_a, centered_b)

    def predict_item_based(self, user_id: int, candidate_ids: list[int]) -> dict[int, float]:
        """Predict scores for candidate movies using Item-Item CF."""
        user_hist = self.user_ratings.get(user_id, {})
        if not user_hist:
            return {}
        predictions: dict[int, float] = {}
        for cand_id in candidate_ids:
            if cand_id in user_hist:
                continue
            num = 0.0
            den = 0.0
            for rated_id, rating in user_hist.items():
                sim = self.item_similarity(cand_id, rated_id)
                if sim > 0.0:
                    num += sim * rating
                    den += sim
            if den > 0.0:
                predictions[cand_id] = num / den
        return predictions

    def predict_user_based(
        self, user_id: int, candidate_ids: list[int], top_k_neighbors: int = 15
    ) -> dict[int, float]:
        """Predict scores for candidate movies using User-User CF."""
        user_hist = self.user_ratings.get(user_id, {})
        if not user_hist:
            return {}
        neighbors = []
        for other_id in self.user_ratings:
            if other_id == user_id:
                continue
            sim = self.user_similarity(user_id, other_id)
            if sim > 0.0:
                neighbors.append((other_id, sim))
        neighbors.sort(key=lambda pair: -pair[1])
        neighbors = neighbors[:top_k_neighbors]
        if not neighbors:
            return {}

        user_mean = self.user_means.get(user_id, 3.0)
        predictions: dict[int, float] = {}
        for cand_id in candidate_ids:
            if cand_id in user_hist:
                continue
            num = 0.0
            den = 0.0
            for other_id, sim in neighbors:
                other_ratings = self.user_ratings[other_id]
                if cand_id in other_ratings:
                    other_mean = self.user_means.get(other_id, 3.0)
                    num += sim * (other_ratings[cand_id] - other_mean)
                    den += abs(sim)
            if den > 0.0:
                predictions[cand_id] = max(1.0, min(5.0, user_mean + (num / den)))
        return predictions
