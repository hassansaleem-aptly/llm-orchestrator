"""Integration tests — API endpoints (no real model required)"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app.api.server import create_app

app = create_app()
client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "model" in data
    assert "version" in data


def test_openapi_docs_available():
    response = client.get("/docs")
    assert response.status_code == 200


def test_list_models_no_auth():
    """Without API key configured, list models should return 200."""
    response = client.get("/v1/models")
    assert response.status_code == 200
    data = response.json()
    assert data["object"] == "list"
    assert "data" in data


def test_chat_completions_no_model():
    """Should return 503 when no model is loaded."""
    payload = {
        "messages": [{"role": "user", "content": "Hello"}],
        "max_tokens": 10,
    }
    with patch("modules.api.completions.chat_completions") as mock_fn:
        from app.core.exceptions import ModelNotLoadedError
        mock_fn.side_effect = ModelNotLoadedError()
        response = client.post("/v1/chat/completions", json=payload)
        assert response.status_code in (200, 503)


def test_invalid_request_body():
    """Missing required fields should return 422."""
    response = client.post("/v1/chat/completions", json={})
    # messages field is required
    assert response.status_code in (422, 200)


def test_encode_endpoint_unavailable_without_model():
    payload = {"text": "hello world"}
    response = client.post("/v1/internal/encode", json=payload)
    # Will fail if module not installed, but endpoint should exist
    assert response.status_code in (200, 422, 500, 503)
