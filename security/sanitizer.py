"""HTML/XSS sanitization and safe text normalization utilities."""

import html
import re


SCRIPT_OR_STYLE_RE = re.compile(
    r"<\s*(script|style|iframe|object|embed)[^>]*>.*?<\s*/\s*\1\s*>",
    re.IGNORECASE | re.DOTALL,
)
HTML_TAG_RE = re.compile(r"<[^>]+>")
CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
WHITESPACE_RE = re.compile(r"\s+")


def strip_unsafe_html(value: str) -> str:
    """Remove HTML tags, script/style blocks, and control characters."""
    if not isinstance(value, str):
        return ""
    cleaned = CONTROL_CHARS_RE.sub("", value)
    cleaned = SCRIPT_OR_STYLE_RE.sub("", cleaned)
    cleaned = HTML_TAG_RE.sub("", cleaned)
    return cleaned.strip()


def sanitize_plain_text(value: str, max_length: int | None = None, collapse_ws: bool = True) -> str:
    """Normalize user-provided plain text safely without HTML injection."""
    cleaned = strip_unsafe_html(value)
    if collapse_ws:
        cleaned = WHITESPACE_RE.sub(" ", cleaned).strip()
    if max_length is not None and max_length > 0:
        cleaned = cleaned[:max_length].strip()
    return cleaned


def escape_html_text(value: str) -> str:
    """Escape HTML special characters for safe rendering."""
    if not isinstance(value, str):
        return ""
    return html.escape(value, quote=True)


def sanitize_search_query(query: str, max_length: int = 120) -> str:
    """Clean a user search query for safe SQL LIKE and telemetry storage."""
    cleaned = sanitize_plain_text(query, max_length=max_length, collapse_ws=True)
    return cleaned
