"""Thread-safe LRU + TTL in-memory cache manager with namespace invalidation."""

import threading
import time
from collections import OrderedDict
from dataclasses import dataclass
from functools import wraps


@dataclass
class _CacheEntry:
    value: object
    expires_at: float


class LRUTTLCache:
    """Bounded thread-safe LRU cache with per-entry TTL and hit/miss metrics."""

    def __init__(self, max_entries: int = 2048, default_ttl: int = 300):
        self.max_entries = max(16, int(max_entries))
        self.default_ttl = max(1, int(default_ttl))
        self._lock = threading.Lock()
        self._store: OrderedDict[str, _CacheEntry] = OrderedDict()
        self.hits = 0
        self.misses = 0
        self.evictions = 0

    def get(self, key: str):
        """Fetch a cached value if present and unexpired; otherwise return None."""
        now = time.monotonic()
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                self.misses += 1
                return None
            if now >= entry.expires_at:
                self._store.pop(key, None)
                self.misses += 1
                return None
            self._store.move_to_end(key)
            self.hits += 1
            return entry.value

    def set(self, key: str, value, ttl: int | None = None) -> None:
        """Store a value with optional TTL override, evicting LRU if full."""
        ttl_seconds = max(1, int(ttl if ttl is not None else self.default_ttl))
        expires_at = time.monotonic() + ttl_seconds
        with self._lock:
            if key in self._store:
                self._store.move_to_end(key)
            self._store[key] = _CacheEntry(value=value, expires_at=expires_at)
            while len(self._store) > self.max_entries:
                self._store.popitem(last=False)
                self.evictions += 1

    def delete(self, key: str) -> bool:
        """Remove a single key from the cache."""
        with self._lock:
            return self._store.pop(key, None) is not None

    def invalidate_prefix(self, prefix: str) -> int:
        """Remove all keys matching a namespace prefix."""
        with self._lock:
            keys = [k for k in self._store if k.startswith(prefix)]
            for key in keys:
                self._store.pop(key, None)
            return len(keys)

    def clear(self) -> None:
        """Flush all entries from the cache."""
        with self._lock:
            self._store.clear()

    def stats(self) -> dict:
        """Return cache utilization and hit-ratio statistics."""
        with self._lock:
            total = self.hits + self.misses
            hit_rate = round((self.hits / total) * 100, 2) if total else 0.0
            return {
                "entries": len(self._store),
                "max_entries": self.max_entries,
                "hits": self.hits,
                "misses": self.misses,
                "evictions": self.evictions,
                "hit_rate_percent": hit_rate,
            }


cache_manager = LRUTTLCache()


def cached(namespace: str, ttl: int | None = None, key_fn=None):
    """Decorator caching function return values under a structured namespace."""

    def decorator(func):
        @wraps(func)
        def wrapped(*args, **kwargs):
            suffix = (
                key_fn(*args, **kwargs)
                if key_fn
                else f"{args}:{sorted(kwargs.items())}"
            )
            cache_key = f"{namespace}:{suffix}"
            hit = cache_manager.get(cache_key)
            if hit is not None:
                return hit
            result = func(*args, **kwargs)
            cache_manager.set(cache_key, result, ttl=ttl)
            return result

        return wrapped

    return decorator
