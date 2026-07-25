from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_get_models_shape():
    fake = {
        "default": {"provider": "deepseek", "model": "deepseek-v4-pro"},
        "providers": [
            {
                "id": "deepseek",
                "label": "DeepSeek",
                "available": True,
                "models": [{"id": "deepseek-v4-pro", "label": "deepseek-v4-pro"}],
            },
            {
                "id": "ollama",
                "label": "Ollama",
                "available": False,
                "error": "无法连接 Ollama",
                "models": [],
            },
        ],
    }
    with patch("api.routes.list_models", return_value=fake):
        resp = client.get("/api/models")
    assert resp.status_code == 200
    body = resp.json()
    assert body["default"]["provider"] == "deepseek"
    assert len(body["providers"]) == 2


def test_chat_rejects_invalid_provider():
    resp = client.post(
        "/api/chat",
        json={"question": "hello", "provider": "openai", "model": "gpt"},
    )
    assert resp.status_code == 400


def test_chat_rejects_ollama_without_model():
    resp = client.post(
        "/api/chat",
        json={"question": "hello", "provider": "ollama"},
    )
    assert resp.status_code == 400


def test_chat_defaults_to_deepseek(monkeypatch):
    called = {}

    def fake_loop(question, max_rounds, on_event=None, provider="deepseek", model=None):
        called["provider"] = provider
        called["model"] = model
        if on_event:
            on_event("answer", {"content": "ok"})
        return "ok"

    with patch("api.routes.run_agent_loop", side_effect=fake_loop):
        with client.stream("POST", "/api/chat", json={"question": "hello"}) as resp:
            assert resp.status_code == 200
            list(resp.iter_bytes())
    assert called["provider"] == "deepseek"
    assert called["model"] == "deepseek-v4-pro"
