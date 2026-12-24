"""Reusable pagination and sorting helpers for catalog and list endpoints."""

from dataclasses import dataclass
from math import ceil


@dataclass(frozen=True)
class PageParams:
    """Validated pagination parameters."""

    page: int
    per_page: int

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.per_page


def parse_page_params(
    args,
    default_per_page: int = 12,
    max_per_page: int = 48,
) -> PageParams:
    """Extract and bound page and per_page values from request query arguments."""
    try:
        page = int(args.get("page", 1))
    except (TypeError, ValueError):
        page = 1
    try:
        per_page = int(args.get("per_page", default_per_page))
    except (TypeError, ValueError):
        per_page = default_per_page

    page = max(1, page)
    per_page = max(1, min(per_page, max_per_page))
    return PageParams(page=page, per_page=per_page)


def paginate_sequence(items: list, page: int, per_page: int) -> dict:
    """Paginate an in-memory sequence and return a standardized envelope."""
    total = len(items)
    pages = max(1, ceil(total / per_page)) if total else 0
    start = (page - 1) * per_page
    end = start + per_page
    return {
        "items": items[start:end],
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
        "has_next": page < pages,
        "has_prev": page > 1 and pages > 0,
    }


def paginate_query(query, page: int, per_page: int) -> tuple[list, dict]:
    """Execute a bounded SQLAlchemy query and return (rows, pagination_meta)."""
    total = query.count()
    pages = max(1, ceil(total / per_page)) if total else 0
    rows = query.offset((page - 1) * per_page).limit(per_page).all()
    meta = {
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
        "has_next": page < pages,
        "has_prev": page > 1 and pages > 0,
    }
    return rows, meta
