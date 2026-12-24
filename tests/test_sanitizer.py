"""Tests for HTML/XSS sanitization and safe text normalization."""

from security.sanitizer import (
    escape_html_text,
    sanitize_plain_text,
    sanitize_search_query,
    strip_unsafe_html,
)


def test_strip_unsafe_html_removes_scripts_and_tags():
    raw = '<script>alert("xss")</script><b>Great</b> movie! <img src=x onerror=alert(1)>'
    assert strip_unsafe_html(raw) == "Great movie!"


def test_sanitize_plain_text_bounds_and_normalizes_whitespace():
    raw = "  Hello\x00   world   from   CineMatch  "
    assert sanitize_plain_text(raw, max_length=18) == "Hello world from C"


def test_escape_html_and_search_query():
    assert escape_html_text('<a href="x">') == "&lt;a href=&quot;x&quot;&gt;"
    assert sanitize_search_query("  inception   2010  ") == "inception 2010"
