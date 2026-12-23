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


class Config:
    SECRET_KEY = CONFIGURED_SECRET_KEY or secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///cinematch.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv(
        "COOKIE_SECURE", "true" if APP_ENV == "production" else "false"
    ).lower() == "true"
    REMEMBER_COOKIE_HTTPONLY = True
    WTF_CSRF_TIME_LIMIT = 3600
    TMDB_API_KEY = os.getenv("TMDB_API_KEY", "").strip()
    TMDB_BASE_URL = "https://api.themoviedb.org/3"
    TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p"
    ITEMS_PER_PAGE = 12
    MAX_ITEMS_PER_PAGE = 48
