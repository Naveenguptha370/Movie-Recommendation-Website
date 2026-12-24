"""HTTP ETag and Cache-Control helpers for read-heavy public API responses."""

import hashlib
import json

from flask import Response, jsonify, make_response, request


def compute_etag(payload) -> str:
    """Compute a deterministic weak ETag for a JSON-serializable payload."""
    encoded = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    digest = hashlib.sha256(encoded).hexdigest()[:20]
    return f'W/"{digest}"'


def json_with_cache(payload, max_age: int = 60, public: bool = True) -> Response:
    """Return a JSON response with ETag validation (304) and Cache-Control headers."""
    etag = compute_etag(payload)
    if request.headers.get("If-None-Match") == etag:
        response = make_response("", 304)
        response.headers["ETag"] = etag
        return response

    response = jsonify(payload)
    response.headers["ETag"] = etag
    visibility = "public" if public else "private"
    response.headers["Cache-Control"] = f"{visibility}, max-age={max(0, int(max_age))}"
    return response
