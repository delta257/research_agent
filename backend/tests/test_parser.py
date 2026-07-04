import pytest
from agent.parser import parse_decision


def test_parse_valid_json():
    raw = '{"action": "search", "reasoning": "broad search", "query": "EV market 2025"}'
    d = parse_decision(raw)
    assert d.action == "search"
    assert d.query == "EV market 2025"
    assert d.reasoning == "broad search"


def test_parse_json_wrapped_in_markdown():
    raw = '```json\n{"action": "fetch", "reasoning": "read source", "url": "https://a.com"}\n```'
    d = parse_decision(raw)
    assert d.action == "fetch"
    assert d.url == "https://a.com"


def test_parse_invalid_json_raises():
    with pytest.raises(ValueError):
        parse_decision("not json at all")
