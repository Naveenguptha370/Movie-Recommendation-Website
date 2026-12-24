# CineMatch Recommendation Engine

CineMatch implements a transparent, self-contained **Hybrid Recommendation Engine** in pure Python (`ml/`), requiring no external ML services or paid API keys.

## Algorithms

1. **TF-IDF Content Similarity (`ml/tfidf.py`, `ml/tokenizer.py`)**
   - Extracts weighted tokens from genres (3x), director (2x), keywords (2x), cast, tagline, and stemmed overview text.
   - Computes cosine similarity between candidate films and a user's positively rated/saved/viewed history.

2. **Multi-Signal Content-Based Filtering (`ml/content_based.py`)**
   - Combines explicit favorite genres (+2.2), star ratings `(rating - 3.0) * 0.85`, favorites (+1.1), watchlist (+0.55), and viewing history (+0.2).
   - Tracks director, cast, and release-decade affinity while penalizing genres from low-rated films.

3. **Collaborative Filtering (`ml/collaborative.py`)**
   - **Item-Item CF**: Shrunk cosine similarity across user rating vectors.
   - **User-User CF**: Mean-centered shrunk cosine similarity across top-K nearest neighbors.

4. **Latent Factor Model (`ml/matrix_factorization.py`)**
   - Deterministic SGD Matrix Factorization with global mean, user/item biases, and L2 regularization.

5. **Hybrid Ensemble & MMR Diversity (`ml/hybrid.py`)**
   - Combines normalized scores (`0.40` content, `0.25` item-CF, `0.15` user-CF, `0.10` latent, `0.10` popularity).
   - Applies Maximal Marginal Relevance (MMR) re-ranking to balance relevance with genre diversity.
   - Falls back to popularity + rating for cold-start users, or uses the mood/era/pace quiz (`ml/cold_start.py`).

6. **Explainability & Offline Evaluation (`ml/explainability.py`, `ml/evaluator.py`)**
   - Generates human-readable reasons and signal attribution percentages.
   - Evaluates Precision@K, Recall@K, NDCG@K, Catalog Coverage, and Intra-List Diversity.
