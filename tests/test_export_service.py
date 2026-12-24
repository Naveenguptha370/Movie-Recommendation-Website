"""Tests for CSV, Markdown, and JSON movie export service."""

import json
from datetime import date
from types import SimpleNamespace

from services.export_service import (
    export_movies_as_csv,
    export_movies_as_json,
    export_movies_as_markdown,
)


def test_export_service_formats():
    movies = [
        SimpleNamespace(
            id=1, title="Interstellar", release_date=date(2014, 11, 7),
            genre=["Adventure", "Drama"], director="Christopher Nolan",
            rating=8.4, runtime=169, language="en",
            to_dict=lambda: {"id": 1, "title": "Interstellar"},
        )
    ]
    csv_out = export_movies_as_csv(movies)
    assert "Interstellar" in csv_out
    md_out = export_movies_as_markdown("My Picks", "Best sci-fi", movies)
    assert "# My Picks" in md_out
    assert "| 1 | Interstellar |" in md_out
    json_out = json.loads(export_movies_as_json("My Picks", movies))
    assert json_out["count"] == 1
