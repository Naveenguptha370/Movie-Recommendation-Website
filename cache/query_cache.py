"""Domain-aware query and recommendation caching helpers."""

from cache.cache_manager import cache_manager


NS_CATALOG = "catalog"
NS_TRENDING = "trending"
NS_RECOMMENDATIONS = "recs"
NS_ANALYTICS = "analytics"


def get_cached_catalog(key: str):
    return cache_manager.get(f"{NS_CATALOG}:{key}")


def set_cached_catalog(key: str, value, ttl: int = 180) -> None:
    cache_manager.set(f"{NS_CATALOG}:{key}", value, ttl=ttl)


def get_cached_recommendations(user_id: int, algo: str = "hybrid", limit: int = 10):
    return cache_manager.get(f"{NS_RECOMMENDATIONS}:{user_id}:{algo}:{limit}")


def set_cached_recommendations(
    user_id: int, value, algo: str = "hybrid", limit: int = 10, ttl: int = 180
) -> None:
    cache_manager.set(f"{NS_RECOMMENDATIONS}:{user_id}:{algo}:{limit}", value, ttl=ttl)


def invalidate_catalog_caches() -> int:
    """Invalidate catalog, trending, and all user recommendation caches."""
    count = 0
    count += cache_manager.invalidate_prefix(f"{NS_CATALOG}:")
    count += cache_manager.invalidate_prefix(f"{NS_TRENDING}:")
    count += cache_manager.invalidate_prefix(f"{NS_RECOMMENDATIONS}:")
    count += cache_manager.invalidate_prefix(f"{NS_ANALYTICS}:")
    return count


def invalidate_user_recommendations(user_id: int) -> int:
    """Invalidate cached recommendations for a single user after rating/save/view."""
    return cache_manager.invalidate_prefix(f"{NS_RECOMMENDATIONS}:{user_id}:")
