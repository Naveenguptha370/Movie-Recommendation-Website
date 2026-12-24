"""Tests for brute-force login protection and temporary account lockout."""

from security.lockout import LoginLockoutManager


def test_lockout_triggers_after_max_failures_and_clears_on_success():
    manager = LoginLockoutManager(max_failures=3, lockout_seconds=60)
    assert manager.is_locked("Alice@Example.com") == (False, 0)

    assert manager.record_failure("alice@example.com") == (False, 0)
    assert manager.record_failure("alice@example.com") == (False, 0)
    locked, remaining = manager.record_failure("ALICE@example.com")
    assert locked is True
    assert remaining >= 1

    is_locked, _ = manager.is_locked("alice@example.com")
    assert is_locked is True

    manager.record_success("alice@example.com")
    assert manager.is_locked("alice@example.com") == (False, 0)
