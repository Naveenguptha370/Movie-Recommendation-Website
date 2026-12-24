"""Authentication service with password verification, lockout, and audit integration."""

from flask import current_app
from flask_login import login_user, logout_user
from sqlalchemy import func, or_
from werkzeug.security import check_password_hash, generate_password_hash

from database import db
from models import User, UserPreference
from security.audit import record_audit_event
from security.lockout import lockout_manager
from security.session_service import create_user_session
from security.validators import (
    validate_email_address,
    validate_password_strength,
    validate_username,
)
from services.error_service import (
    AuthenticationError,
    ConflictError,
    RateLimitError,
    ValidationError,
)


def register_account(username: str, email: str, password: str) -> User:
    """Validate, hash, and create a new CineMatch user account."""
    clean_username = validate_username(username)
    clean_email = validate_email_address(email)
    min_len = int(current_app.config.get("PASSWORD_MIN_LENGTH", 10))
    validate_password_strength(password, min_length=min_len)

    existing = User.query.filter(
        or_(
            func.lower(User.username) == clean_username.lower(),
            User.email == clean_email,
        )
    ).first()
    if existing:
        raise ConflictError("An account with that username or email already exists.")

    user = User(
        username=clean_username,
        email=clean_email,
        password_hash=generate_password_hash(password),
        role="user",
        preferences=UserPreference(favorite_genres=[], preferred_language="en"),
    )
    db.session.add(user)
    db.session.commit()
    login_user(user)
    create_user_session(user.id)
    record_audit_event("auth.register", actor_id=user.id, target_type="user", target_id=user.id)
    return user


def authenticate_account(identifier: str, password: str, remember: bool = False) -> User:
    """Verify credentials with brute-force lockout protection and session tracking."""
    ident = (identifier or "").strip()
    if not ident or not isinstance(password, str) or not password:
        raise ValidationError("Username or email and password are required.")

    locked, retry_after = lockout_manager.is_locked(ident)
    if locked:
        raise RateLimitError(
            "Account temporarily locked due to repeated failed sign-ins.",
            details={"retry_after_seconds": retry_after},
        )

    user = User.query.filter(
        or_(
            func.lower(User.username) == ident.lower(),
            User.email == ident.lower(),
        )
    ).first()

    if user is None or not check_password_hash(user.password_hash, password):
        max_fails = int(current_app.config.get("MAX_FAILED_LOGINS", 5))
        lock_secs = int(current_app.config.get("ACCOUNT_LOCKOUT_SECONDS", 300))
        lockout_manager.record_failure(ident, max_failures=max_fails, lockout_seconds=lock_secs)
        record_audit_event(
            "auth.login.failed",
            actor_id=user.id if user else None,
            target_type="user",
            target_id=ident[:64],
        )
        raise AuthenticationError("Invalid credentials.")

    lockout_manager.record_success(ident)
    login_user(user, remember=bool(remember))
    create_user_session(user.id)
    record_audit_event("auth.login.success", actor_id=user.id, target_type="user", target_id=user.id)
    return user


def change_account_password(user: User, current_password: str, new_password: str) -> None:
    """Verify current password and update to a new hashed password."""
    if not check_password_hash(user.password_hash, current_password or ""):
        raise AuthenticationError("Current password is incorrect.")
    min_len = int(current_app.config.get("PASSWORD_MIN_LENGTH", 10))
    validate_password_strength(new_password, min_length=min_len)
    user.password_hash = generate_password_hash(new_password)
    db.session.commit()
    record_audit_event("auth.password.change", actor_id=user.id, target_type="user", target_id=user.id)


def logout_account(user: User) -> None:
    """Sign out the current user and record an audit event."""
    user_id = user.id if user and user.is_authenticated else None
    logout_user()
    if user_id is not None:
        record_audit_event("auth.logout", actor_id=user_id, target_type="user", target_id=user_id)
