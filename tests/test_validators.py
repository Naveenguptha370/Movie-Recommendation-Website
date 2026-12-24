"""Tests for strict input validation helpers."""

import pytest

from security.validators import (
    validate_email_address,
    validate_iso_date,
    validate_language_code,
    validate_optional_url,
    validate_password_strength,
    validate_rating_score,
    validate_string_list,
    validate_username,
)
from services.error_service import ValidationError


def test_username_and_email_validation():
    assert validate_username("  cine_fan99 ") == "cine_fan99"
    with pytest.raises(ValidationError):
        validate_username("ab")
    with pytest.raises(ValidationError):
        validate_username("bad user!")

    assert validate_email_address("User@Example.com") == "user@example.com"
    with pytest.raises(ValidationError):
        validate_email_address("not-an-email")


def test_password_and_url_validation():
    assert validate_password_strength("StrongPass123!") == "StrongPass123!"
    with pytest.raises(ValidationError):
        validate_password_strength("short1")
    with pytest.raises(ValidationError):
        validate_password_strength("onlyletterslong")

    assert validate_optional_url("https://example.com/poster.jpg") == "https://example.com/poster.jpg"
    assert validate_optional_url("") == ""
    with pytest.raises(ValidationError):
        validate_optional_url("javascript:alert(1)")


def test_date_language_rating_and_list_validation():
    assert validate_iso_date("2024-05-10").year == 2024
    assert validate_iso_date("") is None
    with pytest.raises(ValidationError):
        validate_iso_date("10-05-2024")

    assert validate_language_code("en") == "en"
    with pytest.raises(ValidationError):
        validate_language_code("english")

    assert validate_rating_score(5) == 5
    with pytest.raises(ValidationError):
        validate_rating_score(6)
    with pytest.raises(ValidationError):
        validate_rating_score(True)

    assert validate_string_list("Drama, Sci-Fi, Drama") == ["Drama", "Sci-Fi"]
