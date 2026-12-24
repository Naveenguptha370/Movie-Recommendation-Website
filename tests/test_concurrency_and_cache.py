"""Multi-threaded concurrency and stress tests for cache, rate limiter, and lockout."""

from concurrent.futures import ThreadPoolExecutor

from cache.cache_manager import LRUTTLCache
from security.lockout import LoginLockoutManager
from security.rate_limiter import SlidingWindowRateLimiter


def test_lru_cache_thread_safety_under_concurrent_reads_writes():
    cache = LRUTTLCache(max_entries=64, default_ttl=30)

    def worker(tid: int):
        for i in range(50):
            key = f"k:{tid}:{i % 20}"
            cache.set(key, i)
            _ = cache.get(key)
        return True

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(worker, range(8)))
    assert all(results)
    assert cache.stats()["entries"] <= 64


def test_rate_limiter_thread_safety_enforces_exact_cap():
    limiter = SlidingWindowRateLimiter()
    results = []

    def attempt(_):
        allowed, _, _ = limiter.check("concurrent:client", limit=15, window_seconds=60)
        return allowed

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(attempt, range(30)))

    assert sum(1 for r in results if r) == 15
    assert sum(1 for r in results if not r) == 15


def test_lockout_manager_thread_safety():
    manager = LoginLockoutManager(max_failures=5, lockout_seconds=60)

    def fail(_):
        return manager.record_failure("concurrent_user")

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fail, range(10)))
    locked, _ = manager.is_locked("concurrent_user")
    assert locked is True
