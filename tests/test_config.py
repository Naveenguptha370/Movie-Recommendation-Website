"""Tests for application configuration parsing and defaults."""

import importlib

import config


def test_config_defaults_are_safe():
    assert config.Config.APP_NAME == "CineMatch"
    assert config.Config.SESSION_COOKIE_HTTPONLY is True
    assert config.Config.REMEMBER_COOKIE_HTTPONLY is True
    assert config.Config.ITEMS_PER_PAGE == 12
    assert config.Config.MAX_ITEMS_PER_PAGE == 48
    assert config.Config.PASSWORD_MIN_LENGTH >= 8


def test_env_helpers_handle_invalid_and_valid_values(monkeypatch):
    monkeypatch.setenv("TEST_BOOL_ON", "true")
    monkeypatch.setenv("TEST_BOOL_OFF", "0")
    monkeypatch.setenv("TEST_INT_BAD", "not-an-int")
    monkeypatch.setenv("TEST_INT_LOW", "-5")
    monkeypatch.setenv("TEST_FLOAT_OK", "25.5")

    assert config._env_bool("TEST_BOOL_ON") is True
    assert config._env_bool("TEST_BOOL_OFF", default=True) is False
    assert config._env_bool("TEST_BOOL_MISSING", default=True) is True
    assert config._env_int("TEST_INT_BAD", default=42) == 42
    assert config._env_int("TEST_INT_LOW", default=42, minimum=10) == 10
    assert config._env_float("TEST_FLOAT_OK", default=1.0) == 25.5


def test_testing_config_preset():
    importlib.reload(config)
    assert config.TestingConfig.TESTING is True
    assert config.TestingConfig.SQLALCHEMY_DATABASE_URI == "sqlite:///:memory:"
    assert config.TestingConfig.RATE_LIMIT_ENABLED is False
