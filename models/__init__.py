"""CineMatch SQLAlchemy data models package."""

from models.analytics import (
    ViewingHistory,
)
from models.engagement import (
    UserFavorite,
    UserList,
    UserListItem,
    UserRating,
    Watchlist,
)
from models.movie import (
    Movie,
)
from models.user import (
    User,
    UserPreference,
    utc_now,
)

__all__ = [
    "Movie",
    "User",
    "UserFavorite",
    "UserList",
    "UserListItem",
    "UserPreference",
    "UserRating",
    "ViewingHistory",
    "Watchlist",
    "utc_now",
]
