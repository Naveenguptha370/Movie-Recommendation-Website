# CineMatch — Movie Recommendation & Discovery

CineMatch is a responsive movie discovery platform built with Flask and SQLite. Browse a seeded movie collection, keep a personal watchlist, rate films, and receive transparent content-based recommendations shaped by your genres and activity. TMDB enrichment is optional.

## Features

- Responsive dark interface with movie discovery, trending, top-rated, genres, details, search, filters, sorting, and pagination.
- Account registration and login with password hashing, secure session defaults, CSRF protection, and profile preferences.
- User-specific watchlists, 1–5 star ratings, viewing history, and average community ratings.
- Content-based recommendations using favorite genres, ratings, saves, viewing history, film ratings, and popularity. New accounts fall back to popular films.
- Role-protected admin dashboard for movie and member management and collection statistics.
- SQLite persistence through SQLAlchemy, an Alembic migration baseline, first-run schema setup, and realistic local seed films.
- Optional TMDB trending, search, movie details, credits, trailers, posters, and backdrops; no API key is needed for local use.

## Screenshots

Screenshots can be added here after running the application. The app is responsive and can be previewed at `http://127.0.0.1:5000`.

## Technology

- Python 3.10+
- Flask, Flask-Login, Flask-WTF, Flask-SQLAlchemy, Flask-Migrate
- SQLite 3 with SQLAlchemy ORM
- HTML5, custom CSS, JavaScript, Font Awesome
- Optional TMDB API; pytest

## Installation and run

From the project root, create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Open `http://127.0.0.1:5000`. On first run, CineMatch creates the SQLite database at `instance/cinematch.db`, applies available migrations, and seeds the sample movie collection. The app also runs with no `.env` file; a temporary secret key is generated for local sessions. Set a stable, high-entropy `SECRET_KEY` before using persistent accounts.

For command-line schema management:

```powershell
python -m flask --app app db upgrade
python -m flask --app app db migrate -m "describe schema change"
```

Review generated migrations before applying them. Database migrations run automatically on app startup once a migration version is present. To initialize a new administrator, run:

```powershell
python -m flask --app app create-admin
```

The command prompts for a username, email, and confirmed password (the password is not echoed). No default admin credentials are created.

## Environment configuration

Copy `.env.example` to `.env` and configure:

| Variable | Purpose |
| --- | --- |
| `APP_ENV` | Use `production` outside local development; production requires an explicit `SECRET_KEY`. |
| `SECRET_KEY` | Flask session and CSRF signing key. Required in production; use a long random secret. |
| `DATABASE_URL` | SQLAlchemy connection URL. Defaults to `sqlite:///cinematch.db` in Flask's `instance` directory. |
| `TMDB_API_KEY` | Optional server-side TMDB API key. Leave empty to use local sample data. |
| `COOKIE_SECURE` | Set to `true` when serving over HTTPS. |
| `PORT` | Optional local server port; defaults to `5000`. |
| `FLASK_DEBUG` | Set to `true` for local debugging only. |

Never commit `.env`, keys, or production credentials. The application does not send user account information to TMDB.

## API overview

JSON responses use `application/json`. Protected API routes return `401` when signed out and admin routes return `403` for non-admins. Mutating requests use Flask-WTF CSRF protection: read the `csrf-token` meta value from an app page and send it as `X-CSRFToken` with the same session cookie.

| Method | Endpoint | Access | Purpose |
| --- | --- | --- | --- |
| `POST` | `/api/register` | Public | Register with `username`, `email`, and `password` (10+ characters). |
| `POST` | `/api/login` | Public | Sign in with `username` or `email`, `password`, optional `remember`. |
| `POST` | `/api/logout` | Signed in | End the session. |
| `GET` | `/api/movies` | Public | Paginated catalog; supports `q`, `genre`, `year`, `year_from`, `year_to`, `sort`, `page`, `per_page`. |
| `GET` | `/api/movies/<id>` | Public | Movie details; records a view for signed-in users. |
| `GET` | `/api/search?q=...` | Public | Search local titles/overviews; optionally searches TMDB when configured and no local results match. |
| `GET` | `/api/trending` | Public | Trending films, synced from TMDB when configured. |
| `GET` | `/api/top-rated` | Public | Top-rated films, synced from TMDB when configured. |
| `GET` | `/api/watchlist` | Signed in | Current user's saved films. |
| `POST` | `/api/watchlist` | Signed in | Add a `movie_id`; duplicate entries return `409`. |
| `DELETE` | `/api/watchlist/<entry_id>` | Signed in | Remove the caller's watchlist entry. |
| `POST` | `/api/ratings` | Signed in | Add/update a movie's integer `rating` from 1–5. |
| `GET` | `/api/ratings/<movie_id>` | Public | Community average/count and the caller's rating, if signed in. |
| `GET` | `/api/recommendations` | Signed in | Up to 10 personalized films; optional `limit` (capped at 50). |
| `GET`, `PUT` | `/api/profile` | Signed in | Read/update username, favorite genres, and preferred language. |
| `POST`, `PUT`, `DELETE` | `/api/admin/movies[/<id>]` | Admin | Create, update, and delete movies. |
| `GET`, `PUT`, `DELETE` | `/api/admin/users[/<id>]` | Admin | List, change roles, and remove accounts. |
| `GET` | `/api/admin/stats` | Admin | Collection and engagement counts. |

Sort values are `popularity` (default), `rating`, `title`, and `newest`. List responses have an `items` array; paginated catalog responses also include `page`, `per_page`, `total`, and `pages`.

## Testing

```powershell
python -m pytest -q
```

Tests use isolated in-memory SQLite databases and cover authentication/password hashing, route access, movie search/filtering/pagination, watchlist ownership and duplicates, ratings, recommendations, profile preferences, admin operations, and page rendering.

## GitHub workflow

Use focused feature branches and conventional commits. The pull request workflow runs pytest on Python 3.10–3.12; run the relevant tests locally and review generated migrations before opening a pull request. Merge only after review and required checks pass. `ROADMAP.md` contains a 105-task development plan and 110 **proposed** PR records with placeholders; these are proposals, not completed GitHub activity. Only actual, meaningful work should become commits or pull requests.

## Future improvements

- Add browser-level visual regression and accessibility automation.
- Add background TMDB refresh with caching and request quotas.
- Expand moderation, audit history, and production deployment examples.
- Add localization beyond the stored language preference.
