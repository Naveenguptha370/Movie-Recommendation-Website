import re
import os
import sys
from datetime import date
from functools import wraps

import click
from email_validator import EmailNotValidError, validate_email
from flask import (
    Flask,
    abort,
    current_app,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import (
    LoginManager,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_migrate import Migrate, upgrade
from flask_wtf.csrf import CSRFError, CSRFProtect
from sqlalchemy import String, cast, extract, func, or_
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash

from blueprints.admin_api import admin_bp
from blueprints.experiments_api import experiments_bp
from blueprints.health_api import health_bp
from blueprints.movies_api import movies_bp
from blueprints.pages import pages_bp
from blueprints.profile_api import profile_bp
from blueprints.recommendations_api import recommendations_bp
from blueprints.reviews_api import reviews_bp
from blueprints.watchlist_api import watchlist_bp
from cli.management import register_cli_commands
from config import Config
from database import db
from models import Movie, User, UserPreference, UserRating, ViewingHistory, Watchlist
from security.headers import register_security_headers
from security.rate_limiter import register_rate_limit_headers
from seed_data import seed_movies
from services.db_profiler import QueryProfiler
from services.error_service import register_error_handlers
from services.logging_service import configure_logging
from services.movie_service import MovieService, TMDBError
from services.recommendation_service import recommend_movies


login_manager = LoginManager()
csrf = CSRFProtect()
migrate = Migrate()


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    app.config["SESSION_PROTECTION"] = "strong"
    os.makedirs(app.instance_path, exist_ok=True)
    configure_logging(app)
    register_security_headers(app)
    register_rate_limit_headers(app)
    db.init_app(app)
    QueryProfiler().init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    migrate.init_app(app, db)
    login_manager.login_view = "login_page"
    app.register_blueprint(health_bp)
    app.register_blueprint(pages_bp)
    app.register_blueprint(movies_bp)
    app.register_blueprint(watchlist_bp)
    app.register_blueprint(reviews_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(experiments_bp)
    register_cli_commands(app)
    register_error_handlers(app)

    @login_manager.unauthorized_handler
    def unauthorized():
        if request.path.startswith("/api/"):
            return jsonify({"error": "Sign in to access this resource."}), 401
        return redirect(url_for("login_page", next=request.url))

    @app.context_processor
    def template_globals():
        return {"now_year": date.today().year}

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

    migration_command = "db" in sys.argv
    migrations_directory = os.path.join(os.path.dirname(__file__), "migrations")
    migration_versions = os.path.join(migrations_directory, "versions")
    if not migration_command:
        with app.app_context():
            if os.path.isdir(migration_versions) and os.listdir(migration_versions):
                upgrade(directory=migrations_directory)
            else:
                db.create_all()
            seed_movies()

    def api_error(message, status=400):
        return jsonify({"error": message}), status

    def payload():
        data = request.get_json(silent=True)
        return data if isinstance(data, dict) else None

    def query_integer(name, default=None):
        raw = request.args.get(name)
        if raw is None:
            return default
        try:
            return int(raw)
        except ValueError:
            return None

    def genres_from(data):
        values = data.get("genre", data.get("genres", []))
        if isinstance(values, str):
            values = [part.strip() for part in values.split(",") if part.strip()]
        if not isinstance(values, list) or any(
            not isinstance(value, str) for value in values
        ):
            raise ValueError("Genres must be a list of names.")
        return list(dict.fromkeys(value.strip() for value in values if value.strip()))

    def movie_values(data, movie=None):
        title = data.get("title", movie.title if movie else "")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("A movie title is required.")
        values = {"title": title.strip()}
        fields = (
            "overview",
            "poster_url",
            "backdrop_url",
            "director",
            "trailer_url",
        )
        for field in fields:
            if field in data:
                values[field] = str(data[field] or "").strip()
        if "genre" in data or "genres" in data:
            values["genre"] = genres_from(data)
        elif movie is None:
            values["genre"] = []
        if "release_date" in data:
            raw_date = data["release_date"]
            try:
                values["release_date"] = date.fromisoformat(raw_date) if raw_date else None
            except (TypeError, ValueError) as error:
                raise ValueError("Release date must use YYYY-MM-DD format.") from error
        elif movie is None:
            values["release_date"] = None
        for field in ("rating", "popularity", "runtime"):
            if field in data:
                try:
                    value = float(data[field]) if field != "runtime" else int(data[field])
                except (TypeError, ValueError) as error:
                    raise ValueError(f"{field.title()} must be a valid number.") from error
                if value < 0 or (field == "rating" and value > 10):
                    raise ValueError(f"{field.title()} is outside its valid range.")
                values[field] = value
            elif movie is None and field in ("rating", "popularity"):
                values[field] = 0
            elif movie is None and field == "runtime":
                values[field] = None
        if "cast" in data or "cast_members" in data:
            cast_members = data.get("cast", data.get("cast_members"))
            if isinstance(cast_members, str):
                cast_members = [name.strip() for name in cast_members.split(",")]
            if not isinstance(cast_members, list) or any(
                not isinstance(name, str) for name in cast_members
            ):
                raise ValueError("Cast must be a list of names.")
            values["cast_members"] = list(
                dict.fromkeys(name.strip() for name in cast_members if name.strip())
            )
        elif movie is None:
            values["cast_members"] = []
        return values

    def serialize_movies(movies):
        ids = [movie.id for movie in movies]
        rating_rows = (
            db.session.query(
                UserRating.movie_id,
                func.avg(UserRating.rating),
                func.count(UserRating.id),
            )
            .filter(UserRating.movie_id.in_(ids))
            .group_by(UserRating.movie_id)
            .all()
            if ids
            else []
        )
        ratings = {
            movie_id: (float(average), count)
            for movie_id, average, count in rating_rows
        }
        user_ratings = {}
        if current_user.is_authenticated and ids:
            user_ratings = {
                movie_id: rating
                for movie_id, rating in db.session.query(
                    UserRating.movie_id, UserRating.rating
                )
                .filter(
                    UserRating.user_id == current_user.id,
                    UserRating.movie_id.in_(ids),
                )
                .all()
            }
        result = []
        for movie in movies:
            average, count = ratings.get(movie.id, (None, 0))
            result.append(
                movie.to_dict(
                    user_rating=user_ratings.get(movie.id),
                    average_user_rating=average,
                    rating_count=count,
                )
            )
        return result

    def admin_required(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if not current_user.is_admin:
                if request.path.startswith("/api/"):
                    return api_error("Administrator access is required.", 403)
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    @app.get("/")
    def home_page():
        return render_template("index.html", page_title="Discover your next favorite")

    @app.get("/login")
    def login_page():
        return render_template("login.html", page_title="Welcome back")

    @app.get("/register")
    def register_page():
        return render_template("register.html", page_title="Create your account")

    @app.get("/discover")
    def discover_page():
        return render_template("discover.html", page_title="Discover movies")

    @app.get("/trending")
    def trending_page():
        return render_template("trending.html", page_title="Trending this week")

    @app.get("/top-rated")
    def top_rated_page():
        return render_template("discover.html", page_title="Top rated", initial_sort="rating")

    @app.get("/genres")
    def genres_page():
        return render_template("discover.html", page_title="Browse by genre")

    @app.get("/movies/<int:movie_id>")
    def movie_page(movie_id):
        return render_template(
            "movie_details.html", page_title="Movie details", movie_id=movie_id
        )

    @app.get("/recommendations")
    @login_required
    def recommendations_page():
        return render_template("recommendations.html", page_title="Picked for you")

    @app.get("/watchlist")
    @login_required
    def watchlist_page():
        return render_template("watchlist.html", page_title="Your watchlist")

    @app.get("/profile")
    @login_required
    def profile_page():
        return render_template("profile.html", page_title="Your profile")

    @app.get("/admin")
    @admin_required
    def admin_page():
        return render_template("admin_dashboard.html", page_title="Admin dashboard")

    @app.get("/about")
    def about_page():
        return render_template("about.html", page_title="About CineMatch")

    @app.post("/api/register")
    def api_register():
        data = payload()
        if data is None:
            return api_error("A JSON request body is required.")
        username = data.get("username")
        email = data.get("email")
        password = data.get("password")
        if not isinstance(username, str) or not re.fullmatch(
            r"[A-Za-z0-9_]{3,40}", username.strip()
        ):
            return api_error(
                "Username must be 3–40 characters using letters, numbers, or underscores."
            )
        if not isinstance(email, str):
            return api_error("Enter a valid email address.")
        try:
            email = validate_email(email.strip(), check_deliverability=False).normalized
        except EmailNotValidError:
            return api_error("Enter a valid email address.")
        if not isinstance(password, str) or len(password) < 10:
            return api_error("Password must be at least 10 characters long.")
        if User.query.filter(
            or_(func.lower(User.username) == username.strip().lower(), User.email == email)
        ).first():
            return api_error("An account with that username or email already exists.", 409)
        user = User(
            username=username.strip(),
            email=email,
            password_hash=generate_password_hash(password),
        )
        db.session.add(user)
        db.session.flush()
        user.preferences = UserPreference()
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return api_error("An account with that username or email already exists.", 409)
        login_user(user)
        return jsonify({"user": user.to_dict()}), 201

    @app.post("/api/login")
    def api_login():
        data = payload()
        if data is None:
            return api_error("A JSON request body is required.")
        identity = data.get("username", data.get("email", ""))
        password = data.get("password", "")
        if not isinstance(identity, str) or not isinstance(password, str):
            return api_error("Enter your account details.")
        identity = identity.strip()
        user = User.query.filter(
            or_(func.lower(User.username) == identity.lower(), User.email == identity.lower())
        ).first()
        if not user or not check_password_hash(user.password_hash, password):
            return api_error("The email, username, or password is incorrect.", 401)
        login_user(user, remember=data.get("remember") is True)
        return jsonify({"user": user.to_dict()})

    @app.post("/api/logout")
    @login_required
    def api_logout():
        logout_user()
        return jsonify({"message": "You have been signed out."})

    @app.get("/api/movies")
    def api_movies():
        query = Movie.query
        search = request.args.get("q", "").strip()
        genre = request.args.get("genre", "").strip()
        if len(search) > 120:
            return api_error("Search query is too long.")
        if len(genre) > 80:
            return api_error("Genre filter is too long.")
        if search:
            term = f"%{search}%"
            query = query.filter(
                or_(Movie.title.ilike(term), Movie.overview.ilike(term))
            )
        if genre:
            query = query.filter(
                func.lower(cast(Movie.genre, String)).like(f'%"{genre.lower()}"%')
            )
        year = query_integer("year")
        year_from = query_integer("year_from")
        year_to = query_integer("year_to")
        for name, value in (("year", year), ("year_from", year_from), ("year_to", year_to)):
            if request.args.get(name) is not None and value is None:
                return api_error(f"{name} must be a whole number.")
        if any(value is not None and not 1888 <= value <= 2100 for value in (year, year_from, year_to)):
            return api_error("Release year must be between 1888 and 2100.")
        if year_from is not None and year_to is not None and year_from > year_to:
            return api_error("year_from must not be later than year_to.")
        if year is not None:
            query = query.filter(extract("year", Movie.release_date) == year)
        if year_from is not None:
            query = query.filter(extract("year", Movie.release_date) >= year_from)
        if year_to is not None:
            query = query.filter(extract("year", Movie.release_date) <= year_to)
        sort = request.args.get("sort", "popularity")
        if sort not in ("popularity", "rating", "title", "newest"):
            return api_error("Sort must be popularity, rating, title, or newest.")
        if sort == "rating":
            query = query.order_by(Movie.rating.desc(), Movie.popularity.desc())
        elif sort == "title":
            query = query.order_by(Movie.title.asc())
        elif sort == "newest":
            query = query.order_by(Movie.release_date.desc().nullslast())
        else:
            query = query.order_by(Movie.popularity.desc(), Movie.rating.desc())
        page = query_integer("page", 1)
        per_page = query_integer("per_page", app.config["ITEMS_PER_PAGE"])
        if page is None or per_page is None:
            return api_error("Page and per_page must be whole numbers.")
        if page < 1 or per_page < 1:
            return api_error("Page and per_page must be positive.")
        per_page = min(per_page, app.config["MAX_ITEMS_PER_PAGE"])
        pagination = query.paginate(
            page=page, per_page=per_page, error_out=False, max_per_page=per_page
        )
        return jsonify(
            {
                "items": serialize_movies(pagination.items),
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total": pagination.total,
                "pages": pagination.pages,
            }
        )

    @app.get("/api/search")
    def api_search():
        term = request.args.get("q", "").strip()
        if len(term) > 120:
            return api_error("Search query is too long.")
        query = Movie.query.filter(
            or_(Movie.title.ilike(f"%{term}%"), Movie.overview.ilike(f"%{term}%"))
        )
        movies = query.order_by(Movie.popularity.desc()).limit(48).all() if term else []
        if not movies and term and current_app_has_tmdb():
            movies = MovieService().search(term)
        return jsonify({"items": serialize_movies(movies)})

    def current_app_has_tmdb():
        return bool(current_app.config.get("TMDB_API_KEY"))

    @app.get("/api/movies/<int:movie_id>")
    def api_movie_detail(movie_id):
        movie = db.session.get(Movie, movie_id)
        if movie is None:
            return api_error("Movie not found.", 404)
        if current_app_has_tmdb() and movie.tmdb_id:
            movie = MovieService().sync_details(movie)
        if current_user.is_authenticated:
            db.session.add(ViewingHistory(user_id=current_user.id, movie_id=movie.id))
            db.session.commit()
        return jsonify({"movie": serialize_movies([movie])[0]})

    @app.get("/api/trending")
    def api_trending():
        if current_app_has_tmdb():
            MovieService().sync_collection("trending")
        movies = Movie.query.order_by(Movie.popularity.desc(), Movie.rating.desc()).limit(24).all()
        return jsonify({"items": serialize_movies(movies)})

    @app.get("/api/top-rated")
    def api_top_rated():
        if current_app_has_tmdb():
            MovieService().sync_collection("top-rated")
        movies = Movie.query.order_by(Movie.rating.desc(), Movie.popularity.desc()).limit(24).all()
        return jsonify({"items": serialize_movies(movies)})

    @app.get("/api/watchlist")
    @login_required
    def api_watchlist():
        entries = (
            Watchlist.query.filter_by(user_id=current_user.id)
            .order_by(Watchlist.added_at.desc())
            .all()
        )
        return jsonify(
            {
                "items": serialize_movies([entry.movie for entry in entries]),
                "watchlist_ids": [entry.id for entry in entries],
            }
        )

    @app.post("/api/watchlist")
    @login_required
    def api_watchlist_add():
        data = payload()
        movie_id = data.get("movie_id") if data else None
        if isinstance(movie_id, bool) or not isinstance(movie_id, int):
            return api_error("A valid movie_id is required.")
        movie = db.session.get(Movie, movie_id)
        if movie is None:
            return api_error("Movie not found.", 404)
        if Watchlist.query.filter_by(user_id=current_user.id, movie_id=movie.id).first():
            return api_error("This movie is already in your watchlist.", 409)
        entry = Watchlist(user_id=current_user.id, movie_id=movie.id)
        db.session.add(entry)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return api_error("This movie is already in your watchlist.", 409)
        return jsonify({"message": "Added to your watchlist.", "watchlist_id": entry.id}), 201

    @app.delete("/api/watchlist/<int:entry_id>")
    @login_required
    def api_watchlist_remove(entry_id):
        entry = Watchlist.query.filter_by(id=entry_id, user_id=current_user.id).first()
        if entry is None:
            return api_error("Watchlist entry not found.", 404)
        db.session.delete(entry)
        db.session.commit()
        return jsonify({"message": "Removed from your watchlist."})

    @app.post("/api/ratings")
    @login_required
    def api_rate_movie():
        data = payload()
        if not data:
            return api_error("A JSON request body is required.")
        movie_id = data.get("movie_id")
        rating = data.get("rating")
        if isinstance(movie_id, bool) or not isinstance(movie_id, int):
            return api_error("A valid movie_id is required.")
        if isinstance(rating, bool) or not isinstance(rating, int) or not 1 <= rating <= 5:
            return api_error("Rating must be a whole number from 1 to 5.")
        movie = db.session.get(Movie, movie_id)
        if movie is None:
            return api_error("Movie not found.", 404)
        entry = UserRating.query.filter_by(
            user_id=current_user.id, movie_id=movie.id
        ).first()
        if entry:
            entry.rating = rating
        else:
            entry = UserRating(user_id=current_user.id, movie_id=movie.id, rating=rating)
            db.session.add(entry)
        db.session.commit()
        return jsonify({"message": "Your rating has been saved.", "rating": rating})

    @app.get("/api/ratings/<int:movie_id>")
    def api_movie_ratings(movie_id):
        if db.session.get(Movie, movie_id) is None:
            return api_error("Movie not found.", 404)
        average, count = (
            db.session.query(func.avg(UserRating.rating), func.count(UserRating.id))
            .filter_by(movie_id=movie_id)
            .first()
        )
        user_rating = None
        if current_user.is_authenticated:
            user_rating = UserRating.query.filter_by(
                user_id=current_user.id, movie_id=movie_id
            ).first()
        return jsonify(
            {
                "average": float(average) if average is not None else None,
                "count": count,
                "user_rating": user_rating.rating if user_rating else None,
            }
        )

    @app.get("/api/recommendations")
    @login_required
    def api_recommendations():
        limit = query_integer("limit", 10)
        if limit is None:
            return api_error("limit must be a whole number.")
        if limit < 1:
            return api_error("limit must be positive.")
        movies = recommend_movies(current_user, limit)
        return jsonify({"items": serialize_movies(movies)})

    @app.put("/api/profile")
    @login_required
    def api_update_profile():
        data = payload()
        if data is None:
            return api_error("A JSON request body is required.")
        if "username" in data:
            username = data["username"]
            if not isinstance(username, str) or not re.fullmatch(
                r"[A-Za-z0-9_]{3,40}", username.strip()
            ):
                return api_error("Username must be 3–40 characters using letters, numbers, or underscores.")
            existing = User.query.filter(
                func.lower(User.username) == username.strip().lower(),
                User.id != current_user.id,
            ).first()
            if existing:
                return api_error("That username is already in use.", 409)
            current_user.username = username.strip()
        if "favorite_genres" in data:
            try:
                genres = genres_from({"genre": data["favorite_genres"]})
            except ValueError as error:
                return api_error(str(error))
            if len(genres) > 20:
                return api_error("Choose no more than 20 favorite genres.")
            if current_user.preferences is None:
                current_user.preferences = UserPreference()
            current_user.preferences.favorite_genres = genres
        if "preferred_language" in data:
            language = data["preferred_language"]
            if not isinstance(language, str) or not re.fullmatch(r"[A-Za-z]{2,3}(-[A-Za-z]{2})?", language):
                return api_error("Enter a valid language code.")
            if current_user.preferences is None:
                current_user.preferences = UserPreference()
            current_user.preferences.preferred_language = language
        db.session.commit()
        return jsonify(
            {
                "user": current_user.to_dict(),
                "preferences": {
                    "favorite_genres": current_user.preferences.favorite_genres or [],
                    "preferred_language": current_user.preferences.preferred_language,
                },
            }
        )

    @app.get("/api/profile")
    @login_required
    def api_profile():
        preferences = current_user.preferences
        ratings = UserRating.query.filter_by(user_id=current_user.id).count()
        history = ViewingHistory.query.filter_by(user_id=current_user.id).count()
        return jsonify(
            {
                "user": current_user.to_dict(),
                "preferences": {
                    "favorite_genres": preferences.favorite_genres if preferences else [],
                    "preferred_language": preferences.preferred_language if preferences else "en",
                },
                "stats": {
                    "watchlist": Watchlist.query.filter_by(user_id=current_user.id).count(),
                    "ratings": ratings,
                    "views": history,
                },
            }
        )

    @app.post("/api/admin/movies")
    @admin_required
    def api_admin_create_movie():
        data = payload()
        if data is None:
            return api_error("A JSON request body is required.")
        try:
            movie = Movie(**movie_values(data))
        except ValueError as error:
            return api_error(str(error))
        db.session.add(movie)
        db.session.commit()
        return jsonify({"movie": movie.to_dict()}), 201

    @app.put("/api/admin/movies/<int:movie_id>")
    @admin_required
    def api_admin_update_movie(movie_id):
        movie = db.session.get(Movie, movie_id)
        if movie is None:
            return api_error("Movie not found.", 404)
        data = payload()
        if data is None:
            return api_error("A JSON request body is required.")
        try:
            values = movie_values(data, movie)
        except ValueError as error:
            return api_error(str(error))
        for field, value in values.items():
            setattr(movie, field, value)
        db.session.commit()
        return jsonify({"movie": movie.to_dict()})

    @app.delete("/api/admin/movies/<int:movie_id>")
    @admin_required
    def api_admin_delete_movie(movie_id):
        movie = db.session.get(Movie, movie_id)
        if movie is None:
            return api_error("Movie not found.", 404)
        db.session.delete(movie)
        db.session.commit()
        return jsonify({"message": "Movie deleted."})

    @app.get("/api/admin/users")
    @admin_required
    def api_admin_users():
        users = User.query.order_by(User.created_at.desc()).limit(200).all()
        return jsonify({"items": [user.to_dict() for user in users]})

    @app.put("/api/admin/users/<int:user_id>")
    @admin_required
    def api_admin_update_user(user_id):
        user = db.session.get(User, user_id)
        if user is None:
            return api_error("User not found.", 404)
        data = payload()
        role = data.get("role") if data else None
        if role not in ("user", "admin"):
            return api_error("Role must be user or admin.")
        if user.id == current_user.id and role != "admin":
            return api_error("You cannot remove your own administrator access.", 409)
        user.role = role
        db.session.commit()
        return jsonify({"user": user.to_dict()})

    @app.delete("/api/admin/users/<int:user_id>")
    @admin_required
    def api_admin_delete_user(user_id):
        user = db.session.get(User, user_id)
        if user is None:
            return api_error("User not found.", 404)
        if user.id == current_user.id:
            return api_error("You cannot delete your own account here.", 409)
        db.session.delete(user)
        db.session.commit()
        return jsonify({"message": "User deleted."})

    @app.get("/api/admin/stats")
    @admin_required
    def api_admin_stats():
        return jsonify(
            {
                "users": User.query.count(),
                "movies": Movie.query.count(),
                "watchlist_entries": Watchlist.query.count(),
                "ratings": UserRating.query.count(),
            }
        )

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        if request.path.startswith("/api/"):
            return api_error("Your session token is missing or expired. Refresh and try again.", 400)
        return render_template("error.html", message="Your session expired. Please try again."), 400

    @app.errorhandler(TMDBError)
    def handle_tmdb_error(error):
        if request.path.startswith("/api/"):
            return api_error(str(error), 502)
        return render_template("error.html", message=str(error)), 502

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        if request.path.startswith("/api/"):
            return api_error(error.description, error.code or 500)
        if error.code == 404:
            return render_template("404.html"), 404
        if error.code == 403:
            return render_template("error.html", message="You don't have permission to view this page."), 403
        return render_template("error.html", message=error.description), error.code or 500

    @app.errorhandler(500)
    def handle_internal_error(_error):
        db.session.rollback()
        if request.path.startswith("/api/"):
            return api_error("An unexpected server error occurred.", 500)
        return render_template("error.html", message="Something went wrong. Please try again."), 500

    @app.cli.command("create-admin")
    def create_admin():
        """Create an administrator account using interactive prompts."""
        username = click.prompt("Admin username").strip()
        email = click.prompt("Admin email").strip().lower()
        password = click.prompt(
            "Admin password (10+ characters)", hide_input=True, confirmation_prompt=True
        )
        if not re.fullmatch(r"[A-Za-z0-9_]{3,40}", username):
            raise SystemExit("Username must be 3–40 letters, numbers, or underscores.")
        if len(password) < 10:
            raise SystemExit("Password must be at least 10 characters.")
        try:
            email = validate_email(email, check_deliverability=False).normalized
        except EmailNotValidError as error:
            raise SystemExit("Enter a valid email address.") from error
        if User.query.filter(
            or_(func.lower(User.username) == username.lower(), User.email == email)
        ).first():
            raise SystemExit("That username or email is already registered.")
        db.session.add(
            User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password),
                role="admin",
                preferences=UserPreference(),
            )
        )
        db.session.commit()
        print(f"Administrator {username} created.")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true",
    )
