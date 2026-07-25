import pytest
from llm.provider import get_llm_client, resolve_model


def test_resolve_model_deepseek_default():
    assert resolve_model("deepseek", None) == "deepseek-v4-pro"
    assert resolve_model("deepseek", "") == "deepseek-v4-pro"
    assert resolve_model("deepseek", "deepseek-v4-pro") == "deepseek-v4-pro"


def test_resolve_model_ollama_requires_model():
    with pytest.raises(ValueError, match="model"):
        resolve_model("ollama", None)
    with pytest.raises(ValueError, match="model"):
        resolve_model("ollama", "")


def test_resolve_model_ollama_passthrough():
    assert resolve_model("ollama", "qwen3:14b") == "qwen3:14b"


def test_get_llm_client_deepseek():
    client, default_model = get_llm_client("deepseek")
    assert default_model == "deepseek-v4-pro"
    assert "deepseek" in client.base_url.host or "deepseek" in str(client.base_url)


def test_get_llm_client_ollama():
    client, default_model = get_llm_client("ollama")
    assert default_model == ""
    base = str(client.base_url)
    assert base.rstrip("/").endswith("/v1")


def test_get_llm_client_invalid():
    with pytest.raises(ValueError):
        get_llm_client("openai")
