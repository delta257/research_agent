import os
from pathlib import Path

from dotenv import load_dotenv

# 始终从仓库根目录加载 .env（无论从 backend/ 还是别处启动）
_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_ROOT / ".env")

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
SERPER_API_KEY = os.environ.get("SERPER_API_KEY", "")
MAX_ROUNDS_DEFAULT = int(os.environ.get("MAX_ROUNDS_DEFAULT", "5"))
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-v4-pro"
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
