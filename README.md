# CineMatch — Movie Recommendation & Discovery Platform (v2.0)

CineMatch is a full-stack, self-contained movie discovery and recommendation platform built with Flask and SQLite. It operates **100% locally with zero paid external APIs**, featuring a 180+ movie catalog, 6 curated collections, a pure-Python hybrid ML recommendation engine, community reviews, custom lists, user taste analytics, and an admin moderation & analytics dashboard. (TMDB enrichment remains optional.)

## Key Features

- **Hybrid Recommendation Engine (`ml/`)**: Pure-Python NLP tokenizer, TF-IDF cosine similarity, multi-signal content-based filtering, Item-Item & User-User collaborative filtering, SGD matrix factorization, MMR diversity re-ranking, cold-start onboarding quiz, and human-readable explanations.
- **Discovery & Collections**: Multi-facet search (`q`, `genre`, `year`, `year_from`, `year_to`, `language`, `min_rating`, `max_runtime`, `sort`), fuzzy autocomplete, ETag-cached genre facets, and curated editorial collections.
- **Engagement & Personalization**: Watchlists, favorites, custom movie lists, 1–5 star ratings, written reviews with spoiler blur & helpfulness voting, viewing & recommendation history, in-app notifications, and CSV/Markdown/JSON exports.
- **Personalized User Dashboard & Admin Analytics**: Pure-SVG charts (`static/js/charts.js`), taste profile breakdown, A/B experiment bucketing, review moderation queue, bulk movie import, cache hit-rate stats, and offline quality audits (`Precision@K`, `NDCG@K`, `Coverage`, `Diversity`).
- **Security & Performance**: Sliding-window rate limiting, brute-force account lockout, session tracking/revocation, XSS sanitization, CSRF protection, security headers (CSP, `X-Frame-Options`, `nosniff`), SQLite WAL pragmas, query profiler, and LRU+TTL caching.
- **Accessibility (WCAG 2.1 AA)**: Skip-to-content link, keyboard-navigable tabs and combobox autocomplete, ARIA live announcements, `:focus-visible` outlines, and `prefers-reduced-motion` support.

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Open `http://127.0.0.1:5000` (or `http://127.0.0.1:5000/api-docs` for the API overview).

## CLI Operations & Testing

```powershell
python -m pytest -q
python -m flask --app app create-admin
python -m flask --app app seed-catalog
python -m flask --app app quality-audit
```

## Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [Recommendation Engine](docs/RECOMMENDATION_ENGINE.md)
- [REST API Reference](docs/API_REFERENCE.md)
- [Security Architecture](docs/SECURITY.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Accessibility Guide](docs/ACCESSIBILITY.md)
- [Development Progress](DEVELOPMENT_PROGRESS.md)
