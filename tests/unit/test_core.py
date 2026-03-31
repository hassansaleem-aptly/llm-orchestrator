"""Unit tests — core config & state"""

import pytest
from app.core.config import Settings
from app.core.state import AppState


def test_settings_defaults():
    s = Settings()
    assert s.port == 5000
    assert s.host == "0.0.0.0"
    assert s.default_model == "None"
    assert s.max_tokens == 512


def test_settings_env_override(monkeypatch):
    monkeypatch.setenv("LLM_PORT", "8080")
    monkeypatch.setenv("LLM_API_KEY", "secret")
    s = Settings()
    assert s.port == 8080
    assert s.api_key == "secret"


def test_state_singleton():
    a = AppState()
    b = AppState()
    assert a is b


def test_state_initial_values():
    from app.core.state import state
    assert state.model is None
    assert state.model_name == "None"
    assert state.model_loaded is False


def test_state_reset_model():
    from app.core.state import state
    state.model = object()
    state.model_name = "test-model"
    state.reset_model(keep_name=True)
    assert state.model is None
    assert state.model_name == "test-model"

    state.reset_model(keep_name=False)
    assert state.model_name == "None"
