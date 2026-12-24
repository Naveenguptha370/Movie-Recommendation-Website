# CineMatch REST API Reference

All endpoints return `application/json` (except CSV/Markdown exports) and include `X-Request-ID` and defensive security headers. Mutating requests from browser sessions require `X-CSRFToken`.

## Health & System

- `GET /health` — Liveness probe.
- `GET /ready` — Database readiness probe.
- `GET /api/system/info` — Runtime capabilities (`tmdb_configured`, `cache_enabled`, `rate_limit_enabled`).

## Catalog & Discovery

- `GET /api/v2/movies` — Multi-facet search (`q`, `genre`, `year`, `year_from`, `year_to`, `language`, `min_rating`, `max_runtime`, `sort`, `page`, `per_page`).
- `GET /api/autocomplete?q=...` — Fast title/director autocomplete with fuzzy fallback.
- `GET /api/genres` — ETag-cached genre facets with counts and average rating.
- `GET /api/collections` — ETag-cached curated editorial collections.
- `GET /api/popular` — Top popular films.
- `GET /api/movies/<id>/similar` — TF-IDF cosine similarity recommendations.

## Recommendations & Experiments

- `GET /api/v2/recommendations?limit=10&algorithm=hybrid` — Personalized picks with `score`, `explanation`, `reasons`, and `signals`.
- `GET /api/recommendations/history` — Logged recommendation history.
- `POST /api/recommendations/feedback` — Record `clicked`, `saved`, `liked`, `dismissed`, or `watched`.
- `POST /api/cold-start/quiz` — Onboarding mood/era/pace quiz recommender.
- `GET /api/experiments/variant` — Deterministic A/B algorithm assignment.

## Watchlist, Favorites, Lists, Reviews & Profile

- `GET / POST / DELETE /api/favorites` — Favorite movies.
- `GET / POST / DELETE /api/lists` & `/api/lists/<id>/items` — Custom movie lists.
- `GET /api/watchlist/export.csv` — Download watchlist as CSV.
- `GET /api/export/collection/<slug>.csv|md` — Export curated collections.
- `GET / POST /api/movies/<id>/reviews`, `POST /api/reviews/<id>/vote`, `POST /api/reviews/<id>/report`.
- `GET /api/profile/taste`, `GET / DELETE /api/profile/history`, `GET /api/profile/export`.
- `GET /api/notifications`, `POST /api/notifications/<id>/read`, `POST /api/notifications/read-all`.

## Administration (`admin` role required)

- `GET /api/admin/analytics` — Platform, catalog, and recommendation engagement KPIs.
- `GET /api/admin/quality-audit` — Offline coverage & diversity audit.
- `POST /api/admin/movies/bulk` — Upsert up to 200 movies per request.
- `GET / POST /api/admin/moderation/reports` — Review moderation queue.
- `GET /api/admin/audit` — Immutable security & admin audit trail.
- `POST /api/admin/cache/clear` — Flush catalog & recommendation caches.
