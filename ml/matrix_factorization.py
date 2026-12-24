"""Pure-Python SGD Matrix Factorization (SVD-style latent factor model)."""

import math
import random


class MatrixFactorizationModel:
    """Biased matrix factorization trained via deterministic stochastic gradient descent."""

    def __init__(
        self,
        n_factors: int = 12,
        learning_rate: float = 0.02,
        reg: float = 0.05,
        n_epochs: int = 25,
        seed: int = 42,
    ):
        self.n_factors = n_factors
        self.learning_rate = learning_rate
        self.reg = reg
        self.n_epochs = n_epochs
        self.seed = seed
        self.global_mean = 3.0
        self.user_bias: dict[int, float] = {}
        self.item_bias: dict[int, float] = {}
        self.user_factors: dict[int, list[float]] = {}
        self.item_factors: dict[int, list[float]] = {}

    def fit(self, rating_triples: list[tuple[int, int, float]]) -> "MatrixFactorizationModel":
        """Train user/item latent factors and biases on (user_id, movie_id, rating) triples."""
        self.user_bias.clear()
        self.item_bias.clear()
        self.user_factors.clear()
        self.item_factors.clear()

        if not rating_triples:
            return self

        rng = random.Random(self.seed)
        self.global_mean = sum(r for _, _, r in rating_triples) / len(rating_triples)
        scale = 0.1 / math.sqrt(self.n_factors)

        for uid, mid, _ in rating_triples:
            if uid not in self.user_factors:
                self.user_bias[uid] = 0.0
                self.user_factors[uid] = [rng.uniform(-scale, scale) for _ in range(self.n_factors)]
            if mid not in self.item_factors:
                self.item_bias[mid] = 0.0
                self.item_factors[mid] = [rng.uniform(-scale, scale) for _ in range(self.n_factors)]

        data = list(rating_triples)
        for _ in range(self.n_epochs):
            rng.shuffle(data)
            for uid, mid, rating in data:
                pred = self.predict(uid, mid)
                err = float(rating) - pred

                self.user_bias[uid] += self.learning_rate * (err - self.reg * self.user_bias[uid])
                self.item_bias[mid] += self.learning_rate * (err - self.reg * self.item_bias[mid])

                uf = self.user_factors[uid]
                vf = self.item_factors[mid]
                for k in range(self.n_factors):
                    u_k = uf[k]
                    v_k = vf[k]
                    uf[k] += self.learning_rate * (err * v_k - self.reg * u_k)
                    vf[k] += self.learning_rate * (err * u_k - self.reg * v_k)
        return self

    def predict(self, user_id: int, movie_id: int) -> float:
        """Predict rating in [1.0, 5.0] for a (user_id, movie_id) pair."""
        pred = self.global_mean
        pred += self.user_bias.get(user_id, 0.0)
        pred += self.item_bias.get(movie_id, 0.0)
        uf = self.user_factors.get(user_id)
        vf = self.item_factors.get(movie_id)
        if uf is not None and vf is not None:
            pred += sum(a * b for a, b in zip(uf, vf))
        return max(1.0, min(5.0, pred))
