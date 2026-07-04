from unittest.mock import patch, MagicMock
from tools.serper_search import search
from tools.url_fetch import fetch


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


@patch("tools.url_fetch.trafilatura.extract")
@patch("tools.url_fetch.trafilatura.extract_metadata")
@patch("tools.url_fetch.httpx.get")
def test_fetch_returns_content(mock_get, mock_meta, mock_extract):
    mock_get.return_value = MagicMock(status_code=200, text="<html>body</html>", raise_for_status=lambda: None)
    mock_meta.return_value = MagicMock(title="Page Title")
    mock_extract.return_value = "Article body text here."
    result = fetch("https://example.com/article")
    assert result.error is None
    assert result.title == "Page Title"
    assert "Article body" in result.content


@patch("tools.url_fetch.httpx.get")
def test_fetch_timeout_returns_error(mock_get):
    import httpx
    mock_get.side_effect = httpx.TimeoutException("timeout")
    result = fetch("https://slow.example.com")
    assert result.content == ""
    assert result.error is not None
