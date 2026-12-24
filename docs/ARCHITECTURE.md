# CineMatch System Architecture

CineMatch is a modular Flask web application and recommendation platform designed to run 100% locally with zero paid external APIs (TMDB enrichment is strictly optional).

## Architectural Layers

1. **Presentation & Routing (`blueprints/`, `templates/`, `static/`)**
   - `blueprints/pages.py`: Authenticated and public HTML page routes (`/dashboard`, `/lists`, `/history`, `/collections`, `/admin/analytics`, `/api-docs`).
   - `blueprints/auth_api.py`, `movies_api.py`, `watchlist_api.py`, `reviews_api.py`, `recommendations_api.py`, `profile_api.py`, `admin_api.py`, `health_api.py`: Domain-scoped JSON APIs.
   - `static/css/` & `static/js/`: Design-token CSS modules, pure-SVG charting (`charts.js`), CSRF-aware `CineAPI` client, and WCAG 2.1 AA accessibility helpers (`a11y.js`).

2. **Domain Services (`services/`)**
   - `catalog_service.py`: Multi-facet search, fuzzy title autocomplete, TF-IDF similar movies, genre facets, and batched rating aggregation.
   - `recommendation_service.py`: Hybrid recommender orchestration, `RecommendationLog` telemetry, and `RecommendationFeedback` handling.
   - `watchlist_service.py` & `export_service.py`: Watchlist, favorites, custom lists, CSV/Markdown/JSON exports.
   - `review_service.py`: Sanitized reviews, spoiler flags, helpfulness votes, and moderation reports.
   - `analytics_service.py` & `recommendation_ab_service.py`: Platform KPIs, CTR/engagement analytics, and deterministic A/B experiment bucketing.
   - `admin_service.py`, `profile_service.py`, `notification_service.py`, `logging_service.py`, `error_service.py`, `db_profiler.py`.

3. **Machine Learning Engine (`ml/`)**
   - Pure-Python NLP tokenizer (`tokenizer.py`), TF-IDF cosine similarity (`tfidf.py`), Content-Based recommender (`content_based.py`), Item/User Collaborative Filtering (`collaborative.py`), SGD Matrix Factorization (`matrix_factorization.py`), Bayesian/time-decayed Trending (`trending.py`), Hybrid Ensemble + MMR Diversity (`hybrid.py`), Cold-Start Quiz (`cold_start.py`), Feature Store (`feature_store.py`), Explainability (`explainability.py`), and Offline Evaluator (`evaluator.py`).

4. **Security & Caching (`security/`, `cache/`)**
   - `security/`: `validators.py`, `sanitizer.py`, `headers.py`, `rate_limiter.py`, `lockout.py`, `session_service.py`, `audit.py`, `auth_service.py`.
   - `cache/`: Thread-safe `LRUTTLCache`, domain-aware invalidation (`query_cache.py`), and HTTP ETag/304 support (`http_cache.py`).

5. **Persistence (`database.py`, `models/`, `migrations/`)**
   - SQLite with WAL mode, foreign keys, busy timeout, and Alembic schema migrations across 20 normalized tables.
