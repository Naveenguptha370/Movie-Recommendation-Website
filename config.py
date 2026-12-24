"""Application configuration for CineMatch.

Loads environment variables without requiring paid external API keys and provides
structured defaults for security, caching, rate limiting, pagination, logging,
and the hybrid recommendation engine.
"""

import os
import secrets
from pathlib import Path


from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

APP_ENV = os.getenv("APP_ENV", "development").lower()
CONFIGURED_SECRET_KEY = os.getenv("SECRET_KEY")
if APP_ENV == "production" and not CONFIGURED_SECRET_KEY:
    raise RuntimeError("SECRET_KEY must be configured when APP_ENV=production.")


def _env_bool(name: str, default: bool = False) -> bool:
    """Parse a boolean environment variable safely."""
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int, minimum: int = 0) -> int:
    """Parse an integer environment variable with a lower bound."""
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = int(raw.strip())
    except ValueError:
        return default
    return max(minimum, value)


def _env_float(name: str, default: float, minimum: float = 0.0) -> float:
    """Parse a float environment variable with a lower bound."""
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = float(raw.strip())
    except ValueError:
        return default
    return max(minimum, value)


class Config:
    """Base configuration shared across development, testing, and production."""

    APP_NAME = "CineMatch"
    APP_VERSION = "2.0.0"
    APP_ENV = APP_ENV
    SECRET_KEY = CONFIGURED_SECRET_KEY or secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///cinematch.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }

    # Session and cookie security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = os.getenv("SESSION_COOKIE_SAMESITE", "Lax")
    SESSION_COOKIE_SECURE = _env_bool(
        "COOKIE_SECURE", default=(APP_ENV == "production")
    )
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    PERMANENT_SESSION_LIFETIME = _env_int("SESSION_LIFETIME_SECONDS", 86400 * 7, 300)
    WTF_CSRF_TIME_LIMIT = _env_int("WTF_CSRF_TIME_LIMIT", 3600, 60)

    # Optional TMDB enrichment (never required; app works 100% locally)
    TMDB_API_KEY = os.getenv("TMDB_API_KEY", "").strip()
    TMDB_BASE_URL = "https://api.themoviedb.org/3"
    TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p"
    TMDB_TIMEOUT_SECONDS = _env_int("TMDB_TIMEOUT_SECONDS", 8, 1)

    # Pagination
    ITEMS_PER_PAGE = _env_int("ITEMS_PER_PAGE", 12, 1)
    MAX_ITEMS_PER_PAGE = _env_int("MAX_ITEMS_PER_PAGE", 48, 1)

    # Caching
    CACHE_ENABLED = _env_bool("CACHE_ENABLED", True)
    CACHE_DEFAULT_TTL = _env_int("CACHE_DEFAULT_TTL", 300, 5)
    CACHE_MAX_ENTRIES = _env_int("CACHE_MAX_ENTRIES", 2048, 64)
    RECOMMENDATION_CACHE_TTL = _env_int("RECOMMENDATION_CACHE_TTL", 180, 10)

    # Rate limiting (in-memory sliding window)
    RATE_LIMIT_ENABLED = _env_bool("RATE_LIMIT_ENABLED", True)
    RATE_LIMIT_DEFAULT = _env_int("RATE_LIMIT_DEFAULT", 120, 10)
    RATE_LIMIT_WINDOW_SECONDS = _env_int("RATE_LIMIT_WINDOW_SECONDS", 60, 1)
    RATE_LIMIT_AUTH = _env_int("RATE_LIMIT_AUTH", 20, 3)

    # Account security
    PASSWORD_MIN_LENGTH = _env_int("PASSWORD_MIN_LENGTH", 10, 8)
    MAX_FAILED_LOGINS = _env_int("MAX_FAILED_LOGINS", 5, 2)
    ACCOUNT_LOCKOUT_SECONDS = _env_int("ACCOUNT_LOCKOUT_SECONDS", 300, 30)

    # Logging & profiling
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
    LOG_JSON = _env_bool("LOG_JSON", APP_ENV == "production")
    SLOW_QUERY_THRESHOLD_MS = _env_float("SLOW_QUERY_THRESHOLD_MS", 150.0, 1.0)
    DB_PROFILER_ENABLED = _env_bool("DB_PROFILER_ENABLED", APP_ENV != "production")

    # Hybrid recommendation weights
    REC_WEIGHT_CONTENT = _env_float("REC_WEIGHT_CONTENT", 0.40, 0.0)
    REC_WEIGHT_ITEM_CF = _env_float("REC_WEIGHT_ITEM_CF", 0.25, 0.0)
    REC_WEIGHT_USER_CF = _env_float("REC_WEIGHT_USER_CF", 0.15, 0.0)
    REC_WEIGHT_LATENT = _env_float("REC_WEIGHT_LATENT", 0.10, 0.0)
    REC_WEIGHT_POPULARITY = _env_float("REC_WEIGHT_POPULARITY", 0.10, 0.0)
    REC_DIVERSITY_LAMBDA = _env_float("REC_DIVERSITY_LAMBDA", 0.75, 0.0)


class TestingConfig(Config):
    """Configuration preset for automated pytest runs."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    RATE_LIMIT_ENABLED = False
    CACHE_ENABLED = True
    LOG_JSON = False
