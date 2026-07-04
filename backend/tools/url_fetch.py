import httpx
import trafilatura
from tools.schemas import FetchResult

MAX_CONTENT_LEN = 3000
TIMEOUT = 10.0


def fetch(url: str) -> FetchResult:
    try:
        resp = httpx.get(url, timeout=TIMEOUT, follow_redirects=True)
        resp.raise_for_status()
        html = resp.text
        meta = trafilatura.extract_metadata(html)
        title = meta.title if meta and meta.title else url
        content = trafilatura.extract(html) or ""
        if len(content) > MAX_CONTENT_LEN:
            content = content[:MAX_CONTENT_LEN] + "..."
        if not content:
            return FetchResult(url=url, title=title, content="", error="Failed to extract content")
        return FetchResult(url=url, title=title, content=content)
    except Exception as e:
        return FetchResult(url=url, title="", content="", error=str(e))
