"""HTTP security headers middleware for CineMatch."""


DEFAULT_CSP = (
    "default-src 'self'; "
    "img-src 'self' data: https://image.tmdb.org https://*.tmdb.org; "
    "style-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://fonts.googleapis.com; "
    "font-src 'self' https://cdnjs.cloudflare.com https://fonts.gstatic.com data:; "
    "script-src 'self' 'unsafe-inline'; "
    "frame-ancestors 'none'; "
    "base-uri 'self'; "
    "form-action 'self'"
)


def register_security_headers(app) -> None:
    """Attach defensive HTTP response headers to every response."""
    csp_policy = app.config.get("CONTENT_SECURITY_POLICY", DEFAULT_CSP)
    is_prod = str(app.config.get("APP_ENV", "development")).lower() == "production"

    @app.after_request
    def _apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Permissions-Policy",
            "geolocation=(), microphone=(), camera=()",
        )
        response.headers.setdefault("Content-Security-Policy", csp_policy)
        if is_prod:
            response.headers.setdefault(
                "Strict-Transport-Security",
                "max-age=31536000; includeSubDomains",
            )
        return response
