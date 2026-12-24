"""CineMatch SQLAlchemy data models package."""

from models.analytics import (
    RecommendationFeedback,
    RecommendationLog,
    SearchHistory,
    ViewingHistory,
)
from models.collections import (
    Collection,
    CollectionMovie,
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
from models.reviews import (
    MovieReview,
    ReviewReport,
    ReviewVote,
)
from models.security_models import (
    AuditLog,
    Notification,
    UserSession,
)
from models.user import (
    User,
    UserPreference,
    utc_now,
)

__all__ = [
    "AuditLog",
    "Collection",
    "CollectionMovie",
    "Movie",
    "MovieReview",
    "Notification",
    "RecommendationFeedback",
    "RecommendationLog",
    "ReviewReport",
    "ReviewVote",
    "SearchHistory",
    "User",
    "UserFavorite",
    "UserList",
    "UserListItem",
    "UserPreference",
    "UserRating",
    "UserSession",
    "ViewingHistory",
    "Watchlist",
    "utc_now",
]
