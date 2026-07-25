from openai import OpenAI

from config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL,
    OLLAMA_BASE_URL,
)

VALID_PROVIDERS = ("deepseek", "ollama")


def resolve_model(provider: str, model: str | None) -> str:
    if provider not in VALID_PROVIDERS:
        raise ValueError(f"不支持的 provider: {provider}")
    if provider == "deepseek":
        return model if model else DEEPSEEK_MODEL
    if not model:
        raise ValueError("使用 ollama 时必须提供 model")
    return model


def get_llm_client(provider: str) -> tuple[OpenAI, str]:
    if provider == "deepseek":
        return (
            OpenAI(api_key=DEEPSEEK_API_KEY or "missing", base_url=DEEPSEEK_BASE_URL),
            DEEPSEEK_MODEL,
        )
    if provider == "ollama":
        return (
            OpenAI(api_key="ollama", base_url=f"{OLLAMA_BASE_URL}/v1"),
            "",
        )
    raise ValueError(f"不支持的 provider: {provider}")
