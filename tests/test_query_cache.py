"""Tests for domain-aware query and recommendation cache invalidation."""

from cache.cache_manager import cache_manager
from cache.query_cache import (
    get_cached_catalog,
    get_cached_recommendations,
    invalidate_catalog_caches,
    invalidate_user_recommendations,
    set_cached_catalog,
    set_cached_recommendations,
)


def test_domain_cache_invalidation():
    cache_manager.clear()
    set_cached_catalog("p1", {"items": [1, 2]})
    set_cached_recommendations(7, [10, 20], algo="hybrid", limit=10)
    set_cached_recommendations(8, [30, 40], algo="hybrid", limit=10)

    assert get_cached_catalog("p1") == {"items": [1, 2]}
    assert get_cached_recommendations(7) == [10, 20]

    invalidate_user_recommendations(7)
    assert get_cached_recommendations(7) is None
    assert get_cached_recommendations(8) == [30, 40]

    invalidate_catalog_caches()
    assert get_cached_catalog("p1") is None
    assert get_cached_recommendations(8) is None
