"""Export service for watchlists, custom lists, and curated collections (JSON, CSV, Markdown)."""

import csv
import io
import json


def export_movies_as_csv(movies: list) -> str:
    """Serialize a list of Movie objects or dicts to RFC-4180 CSV."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "title", "year", "genres", "director", "rating", "runtime", "language"])
    for m in movies:
        is_dict = isinstance(m, dict)
        mid = m.get("id") if is_dict else m.id
        title = m.get("title") if is_dict else m.title
        year = m.get("year") if is_dict else (m.release_date.year if m.release_date else "")
        genres = m.get("genre", []) if is_dict else (m.genre or [])
        director = m.get("director", "") if is_dict else (m.director or "")
        rating = m.get("rating", 0) if is_dict else (m.rating or 0)
        runtime = m.get("runtime", "") if is_dict else (m.runtime or "")
        language = m.get("language", "en") if is_dict else (getattr(m, "language", "en") or "en")
        writer.writerow([mid, title, year, ", ".join(genres), director, rating, runtime, language])
    return buffer.getvalue()


def export_movies_as_markdown(title: str, description: str, movies: list) -> str:
    """Render a movie collection or list as a formatted Markdown document."""
    lines = [f"# {title}", ""]
    if description:
        lines.extend([description, ""])
    lines.append(f"Total films: **{len(movies)}**")
    lines.append("")
    lines.append("| # | Title | Year | Genres | Rating | Director |")
    lines.append("| --- | --- | --- | --- | --- | --- |")
    for idx, m in enumerate(movies, start=1):
        is_dict = isinstance(m, dict)
        name = m.get("title") if is_dict else m.title
        year = (m.get("year") or "—") if is_dict else (m.release_date.year if m.release_date else "—")
        genres = ", ".join((m.get("genre", []) if is_dict else (m.genre or []))[:3])
        rating = m.get("rating", 0) if is_dict else (m.rating or 0)
        director = (m.get("director") or "—") if is_dict else (m.director or "—")
        lines.append(f"| {idx} | {name} | {year} | {genres} | {rating} | {director} |")
    lines.append("")
    return "\n".join(lines)


def export_movies_as_json(title: str, movies: list) -> str:
    """Render a movie list as pretty-printed JSON."""
    items = [m if isinstance(m, dict) else m.to_dict() for m in movies]
    return json.dumps({"title": title, "count": len(items), "items": items}, indent=2)
