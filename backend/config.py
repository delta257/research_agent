import os
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
SERPER_API_KEY = os.environ.get("SERPER_API_KEY", "")
MAX_ROUNDS_DEFAULT = int(os.environ.get("MAX_ROUNDS_DEFAULT", "5"))
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_MODEL = "deepseek-v4-pro"
