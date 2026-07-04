import httpx
from config import SERPER_API_KEY
from tools.schemas import SearchResult, SearchResponse

SERPER_URL = "https://google.serper.dev/search"
TOP_N = 5


def search(query: str) -> SearchResponse:
    if not SERPER_API_KEY:
        return SearchResponse(results=[], error="SERPER_API_KEY not configured")

    try:
        resp = httpx.post(
            SERPER_URL,
            headers={"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"},
            json={"q": query, "num": TOP_N},
            timeout=15.0,
        )
        if resp.status_code != 200:
            return SearchResponse(results=[], error=f"Serper API error: {resp.status_code}")

        organic = resp.json().get("organic", [])[:TOP_N]
        results = [
            SearchResult(title=item.get("title", ""), snippet=item.get("snippet", ""), link=item.get("link", ""))
            for item in organic
        ]
        return SearchResponse(results=results)
    except Exception as e:
        return SearchResponse(results=[], error=str(e))
