"""Pure-Python TF-IDF vectorizer and cosine similarity engine."""

import math
from collections import Counter, defaultdict

from ml.tokenizer import movie_to_tokens


class TfidfSimilarityIndex:
    """In-memory TF-IDF index supporting fast cosine similarity queries."""

    def __init__(self):
        self.idf: dict[str, float] = {}
        self.vectors: dict[int, dict[str, float]] = {}
        self.norms: dict[int, float] = {}

    def fit(self, movies: list) -> "TfidfSimilarityIndex":
        """Build TF-IDF vectors for a collection of Movie objects."""
        self.idf.clear()
        self.vectors.clear()
        self.norms.clear()
        if not movies:
            return self

        doc_tokens: dict[int, list[str]] = {}
        doc_freq: dict[str, int] = defaultdict(int)
        for movie in movies:
            tokens = movie_to_tokens(movie)
            doc_tokens[movie.id] = tokens
            for term in set(tokens):
                doc_freq[term] += 1

        total_docs = len(movies)
        self.idf = {
            term: math.log((1.0 + total_docs) / (1.0 + df)) + 1.0
            for term, df in doc_freq.items()
        }

        for movie_id, tokens in doc_tokens.items():
            if not tokens:
                self.vectors[movie_id] = {}
                self.norms[movie_id] = 0.0
                continue
            counts = Counter(tokens)
            length = len(tokens)
            vec = {}
            sq_sum = 0.0
            for term, count in counts.items():
                tf = count / length
                weight = tf * self.idf.get(term, 1.0)
                vec[term] = weight
                sq_sum += weight * weight
            self.vectors[movie_id] = vec
            self.norms[movie_id] = math.sqrt(sq_sum)
        return self

    def cosine_similarity(self, movie_a_id: int, movie_b_id: int) -> float:
        """Compute cosine similarity in [0, 1] between two indexed movies."""
        norm_a = self.norms.get(movie_a_id, 0.0)
        norm_b = self.norms.get(movie_b_id, 0.0)
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        vec_a = self.vectors[movie_a_id]
        vec_b = self.vectors[movie_b_id]
        if len(vec_a) > len(vec_b):
            vec_a, vec_b = vec_b, vec_a
        dot = sum(val * vec_b[term] for term, val in vec_a.items() if term in vec_b)
        return max(0.0, min(1.0, dot / (norm_a * norm_b)))

    def most_similar(self, movie_id: int, top_k: int = 10, exclude_ids: set[int] | None = None) -> list[tuple[int, float]]:
        """Return the top_k most similar movie IDs and similarity scores."""
        if movie_id not in self.vectors:
            return []
        excluded = set(exclude_ids or set())
        excluded.add(movie_id)
        scored = []
        for other_id in self.vectors:
            if other_id in excluded:
                continue
            sim = self.cosine_similarity(movie_id, other_id)
            if sim > 0.0:
                scored.append((other_id, sim))
        scored.sort(key=lambda pair: (-pair[1], pair[0]))
        return scored[:top_k]

    def score_profile(self, positive_weights: dict[int, float], candidate_id: int) -> float:
        """Compute weighted cosine similarity between a user's positive movie profile and a candidate."""
        if not positive_weights or candidate_id not in self.vectors:
            return 0.0
        total_weight = sum(abs(w) for w in positive_weights.values())
        if total_weight == 0.0:
            return 0.0
        score = 0.0
        for seed_id, weight in positive_weights.items():
            if seed_id == candidate_id or seed_id not in self.vectors:
                continue
            score += weight * self.cosine_similarity(seed_id, candidate_id)
        return score / total_weight
