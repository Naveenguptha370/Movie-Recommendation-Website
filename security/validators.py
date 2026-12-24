"""Strict input validation helpers for accounts, movies, reviews, and filters."""

import re
from datetime import date
from urllib.parse import urlparse

from email_validator import EmailNotValidError, validate_email

from services.error_service import ValidationError


USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.-]{3,40}$")
LANGUAGE_PATTERN = re.compile(r"^[a-z]{2}(-[A-Z]{2})?$")
ALLOWED_HTTP_SCHEMES = {"http", "https"}


def validate_username(value: str) -> str:
    """Validate and normalize a CineMatch username."""
    if not isinstance(value, str):
        raise ValidationError("Username must be a string.")
    cleaned = value.strip()
    if not USERNAME_PATTERN.match(cleaned):
        raise ValidationError(
            "Username must be 3-40 characters using letters, numbers, '.', '_', or '-'."
        )
    return cleaned


def validate_email_address(value: str) -> str:
    """Validate and normalize an email address."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("A valid email address is required.")
    try:
        info = validate_email(value.strip(), check_deliverability=False)
        return info.normalized.lower()
    except EmailNotValidError as exc:
        raise ValidationError("Enter a valid email address.") from exc


def validate_password_strength(value: str, min_length: int = 10) -> str:
    """Enforce password length and complexity requirements."""
    if not isinstance(value, str) or len(value) < min_length:
        raise ValidationError(
            f"Password must be at least {min_length} characters long."
        )
    if value.isdigit() or value.isalpha():
        raise ValidationError(
            "Password must include a mix of letters and numbers or symbols."
        )
    return value


def validate_optional_url(value: str, field_name: str = "URL") -> str:
    """Validate an optional HTTP/HTTPS URL, rejecting unsafe schemes."""
    if value is None or value == "":
        return ""
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must be a string.")
    cleaned = value.strip()
    if not cleaned:
        return ""
    if cleaned.startswith("/"):
        return cleaned
    parsed = urlparse(cleaned)
    if parsed.scheme.lower() not in ALLOWED_HTTP_SCHEMES or not parsed.netloc:
        raise ValidationError(f"{field_name} must be a valid http or https URL.")
    return cleaned


def validate_iso_date(value: str, field_name: str = "date") -> date | None:
    """Parse an optional ISO-8601 YYYY-MM-DD date string."""
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        raise ValidationError(f"{field_name} must use YYYY-MM-DD format.")
    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValidationError(f"{field_name} must use YYYY-MM-DD format.") from exc


def validate_language_code(value: str) -> str:
    """Validate an ISO-639-1 language code (e.g., 'en', 'en-US')."""
    if not isinstance(value, str) or not LANGUAGE_PATTERN.match(value.strip()):
        raise ValidationError("Preferred language must be a valid language code like 'en'.")
    return value.strip()


def validate_rating_score(value, min_val: int = 1, max_val: int = 5) -> int:
    """Validate an integer star rating within [min_val, max_val]."""
    if isinstance(value, bool):
        raise ValidationError(f"Rating must be an integer between {min_val} and {max_val}.")
    try:
        score = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            f"Rating must be an integer between {min_val} and {max_val}."
        ) from exc
    if float(value) != score or score < min_val or score > max_val:
        raise ValidationError(f"Rating must be an integer between {min_val} and {max_val}.")
    return score


def validate_string_list(values, field_name: str = "items", max_items: int = 25) -> list[str]:
    """Normalize a list or comma-separated string of unique non-empty strings."""
    if values is None:
        return []
    if isinstance(values, str):
        raw_items = [part.strip() for part in values.split(",") if part.strip()]
    elif isinstance(values, list):
        if any(not isinstance(item, str) for item in values):
            raise ValidationError(f"{field_name} must be a list of strings.")
        raw_items = [item.strip() for item in values if item.strip()]
    else:
        raise ValidationError(f"{field_name} must be a list of strings.")
    deduped = list(dict.fromkeys(raw_items))
    if len(deduped) > max_items:
        raise ValidationError(f"{field_name} cannot exceed {max_items} entries.")
    return deduped
