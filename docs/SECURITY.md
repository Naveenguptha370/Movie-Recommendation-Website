# CineMatch Security Architecture

CineMatch implements defense-in-depth across authentication, session management, input handling, and HTTP responses.

## Controls Implemented

1. **Password Hashing & Policy (`security/auth_service.py`, `security/validators.py`)**
   - Passwords are hashed with Werkzeug's `generate_password_hash` and verified in constant time.
   - Minimum length (10+ characters) and character diversity are enforced.
   - `password_hash` and secrets are never serialized in API responses or logs.

2. **Brute-Force & Rate-Limit Protection (`security/lockout.py`, `security/rate_limiter.py`)**
   - Thread-safe sliding-window rate limiter (`@rate_limit`) returning `429 Too Many Requests` and `X-RateLimit-*` headers.
   - Account lockout after repeated failed login attempts (`MAX_FAILED_LOGINS`, `ACCOUNT_LOCKOUT_SECONDS`).

3. **CSRF & Session Security (`config.py`, `security/session_service.py`)**
   - Flask-WTF CSRF protection on all mutating form and API requests.
   - `HttpOnly`, `SameSite=Lax`, and production `Secure` cookie flags.
   - Tracked `UserSession` records supporting per-session and bulk revocation.

4. **XSS & Input Sanitization (`security/sanitizer.py`, `security/headers.py`)**
   - HTML/script stripping on user-authored reviews, list names, and search queries.
   - Defensive HTTP headers: `Content-Security-Policy`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, and production `Strict-Transport-Security`.

5. **Audit Trail (`security/audit.py`)**
   - Immutable `AuditLog` entries for registrations, logins, password changes, bulk imports, role changes, and moderation actions.
