"""Thread-safe brute-force login protection and temporary account lockout."""

import threading
import time
from collections import defaultdict


class LoginLockoutManager:
    """Tracks failed login attempts per account identifier and enforces cooldowns."""

    def __init__(self, max_failures: int = 5, lockout_seconds: int = 300):
        self.max_failures = max_failures
        self.lockout_seconds = lockout_seconds
        self._lock = threading.Lock()
        self._failures: dict[str, list[float]] = defaultdict(list)
        self._locked_until: dict[str, float] = {}

    def _normalize(self, identifier: str) -> str:
        return (identifier or "").strip().lower()

    def is_locked(self, identifier: str) -> tuple[bool, int]:
        """Return (is_locked, remaining_seconds) for an account identifier."""
        key = self._normalize(identifier)
        if not key:
            return False, 0
        now = time.monotonic()
        with self._lock:
            until = self._locked_until.get(key)
            if until is None:
                return False, 0
            if now >= until:
                self._locked_until.pop(key, None)
                self._failures.pop(key, None)
                return False, 0
            return True, max(1, int(until - now))

    def record_failure(
        self,
        identifier: str,
        max_failures: int | None = None,
        lockout_seconds: int | None = None,
    ) -> tuple[bool, int]:
        """Record a failed login attempt and return (now_locked, remaining_seconds)."""
        key = self._normalize(identifier)
        if not key:
            return False, 0
        limit = max_failures or self.max_failures
        duration = lockout_seconds or self.lockout_seconds
        now = time.monotonic()
        cutoff = now - duration
        with self._lock:
            attempts = [ts for ts in self._failures[key] if ts > cutoff]
            attempts.append(now)
            self._failures[key] = attempts
            if len(attempts) >= limit:
                self._locked_until[key] = now + duration
                return True, duration
            return False, 0

    def record_success(self, identifier: str) -> None:
        """Clear failure history after a successful authentication."""
        key = self._normalize(identifier)
        with self._lock:
            self._failures.pop(key, None)
            self._locked_until.pop(key, None)

    def reset_all(self) -> None:
        """Clear all lockout state (primarily for tests)."""
        with self._lock:
            self._failures.clear()
            self._locked_until.clear()


lockout_manager = LoginLockoutManager()
