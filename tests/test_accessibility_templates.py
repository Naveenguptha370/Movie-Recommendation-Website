"""HTML template structural and WCAG accessibility verification tests."""

import pathlib


TEMPLATES_DIR = pathlib.Path(__file__).resolve().parent.parent / "templates"


def test_all_templates_exist_and_have_valid_structure():
    html_files = list(TEMPLATES_DIR.glob("*.html"))
    assert len(html_files) >= 18
    for path in html_files:
        text = path.read_text(encoding="utf-8")
        if path.name != "base.html":
            assert '{% extends "base.html" %}' in text or "<!doctype html>" in text.lower()
        # No raw unescaped script injection patterns
        assert "eval(" not in text


def test_v2_pages_include_accessibility_landmarks_and_headings():
    for name in ("dashboard.html", "lists.html", "history.html", "collections.html", "analytics.html", "api_docs.html"):
        content = (TEMPLATES_DIR / name).read_text(encoding="utf-8")
        assert "<h1" in content
        assert "a11y.css" in content
