"""Tests for thread-safe LRU TTL cache manager."""

import time

from cache.cache_manager import LRUTTLCache, cache_manager, cached


def test_lru_ttl_cache_eviction_and_prefix_invalidation():
    cache = LRUTTLCache(max_entries=16, default_ttl=60)
    for i in range(20):
        cache.set(f"movies:page:{i}", i)
    assert cache.stats()["entries"] == 16
    assert cache.stats()["evictions"] == 4
    assert cache.get("movies:page:0") is None
    assert cache.get("movies:page:19") == 19

    removed = cache.invalidate_prefix("movies:")
    assert removed == 16
    assert cache.stats()["entries"] == 0


def test_cache_ttl_expiration_and_decorator():
    cache = LRUTTLCache(max_entries=16, default_ttl=1)
    cache.set("short:key", "val", ttl=1)
    assert cache.get("short:key") == "val"
    time.sleep(1.05)
    assert cache.get("short:key") is None

    cache_manager.clear()
    calls = {"count": 0}

    @cached("test_ns", ttl=30)
    def expensive(x):
        calls["count"] += 1
        return x * 2

    assert expensive(5) == 10
    assert expensive(5) == 10
    assert calls["count"] == 1
