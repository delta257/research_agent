from unittest.mock import MagicMock, patch

from llm.models_catalog import list_models, validate_ollama_model


def test_list_models_ollama_unavailable():
    with patch("llm.models_catalog.httpx.get", side_effect=ConnectionError("down")):
        data = list_models()
    assert data["default"] == {"provider": "deepseek", "model": "deepseek-v4-pro"}
    deepseek = next(p for p in data["providers"] if p["id"] == "deepseek")
    ollama = next(p for p in data["providers"] if p["id"] == "ollama")
    assert deepseek["available"] is True
    assert deepseek["models"][0]["id"] == "deepseek-v4-pro"
    assert ollama["available"] is False
    assert ollama["models"] == []
    assert "error" in ollama and ollama["error"]


def test_list_models_ollama_ok():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "models": [
            {"name": "qwen3:14b"},
            {"name": "llama3:8b"},
        ]
    }
    with patch("llm.models_catalog.httpx.get", return_value=mock_resp):
        data = list_models()
    ollama = next(p for p in data["providers"] if p["id"] == "ollama")
    assert ollama["available"] is True
    assert [m["id"] for m in ollama["models"]] == ["qwen3:14b", "llama3:8b"]
    assert "error" not in ollama or not ollama.get("error")


def test_validate_ollama_model_ok():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"models": [{"name": "qwen3:14b"}]}
    with patch("llm.models_catalog.httpx.get", return_value=mock_resp):
        ok, err = validate_ollama_model("qwen3:14b")
    assert ok is True
    assert err == ""


def test_validate_ollama_model_missing():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"models": [{"name": "llama3:8b"}]}
    with patch("llm.models_catalog.httpx.get", return_value=mock_resp):
        ok, err = validate_ollama_model("qwen3:14b")
    assert ok is False
    assert "qwen3:14b" in err or "不在" in err


def test_validate_ollama_model_unreachable():
    with patch("llm.models_catalog.httpx.get", side_effect=ConnectionError("down")):
        ok, err = validate_ollama_model("qwen3:14b")
    assert ok is False
    assert err
