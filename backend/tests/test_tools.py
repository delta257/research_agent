from unittest.mock import patch, MagicMock
from tools.serper_search import search


@patch("tools.serper_search.httpx.post")
def test_search_returns_results(mock_post):
    mock_post.return_value = MagicMock(
        status_code=200,
        json=lambda: {
            "organic": [
                {"title": "T1", "snippet": "S1", "link": "https://a.com"},
                {"title": "T2", "snippet": "S2", "link": "https://b.com"},
            ]
        },
    )
    resp = search("新能源车 2025")
    assert resp.error is None
    assert len(resp.results) == 2
    assert resp.results[0].title == "T1"
    assert resp.results[0].link == "https://a.com"


@patch("tools.serper_search.httpx.post")
def test_search_api_error_returns_empty(mock_post):
    mock_post.return_value = MagicMock(status_code=500, text="Server Error")
    resp = search("test query")
    assert resp.results == []
    assert resp.error is not None
