from dataclasses import dataclass, field


@dataclass
class SearchResult:
    title: str
    snippet: str
    link: str


@dataclass
class SearchResponse:
    results: list[SearchResult] = field(default_factory=list)
    error: str | None = None


@dataclass
class FetchResult:
    url: str
    title: str
    content: str
    error: str | None = None
