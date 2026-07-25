import httpx

from config import DEEPSEEK_MODEL, OLLAMA_BASE_URL

OLLAMA_TIMEOUT = 3.0


def _fetch_ollama_names() -> tuple[list[str] | None, str]:
    """Returns (names, error). names is None on failure."""
    try:
        resp = httpx.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=OLLAMA_TIMEOUT)
        if resp.status_code != 200:
            return None, f"无法连接 Ollama（HTTP {resp.status_code}）"
        names = [m.get("name", "") for m in resp.json().get("models", []) if m.get("name")]
        return names, ""
    except Exception:
        return None, "无法连接 Ollama"


def list_models() -> dict:
    deepseek = {
        "id": "deepseek",
        "label": "DeepSeek",
        "available": True,
        "models": [{"id": DEEPSEEK_MODEL, "label": DEEPSEEK_MODEL}],
    }
    names, err = _fetch_ollama_names()
    if names is None:
        ollama = {
            "id": "ollama",
            "label": "Ollama",
            "available": False,
            "error": err,
            "models": [],
        }
    else:
        ollama = {
            "id": "ollama",
            "label": "Ollama",
            "available": True,
            "models": [{"id": n, "label": n} for n in names],
        }
    return {
        "default": {"provider": "deepseek", "model": DEEPSEEK_MODEL},
        "providers": [deepseek, ollama],
    }


def validate_ollama_model(model: str) -> tuple[bool, str]:
    names, err = _fetch_ollama_names()
    if names is None:
        return False, err or "无法连接 Ollama"
    if model not in names:
        return False, f"本地 Ollama 中不存在模型: {model}"
    return True, ""
