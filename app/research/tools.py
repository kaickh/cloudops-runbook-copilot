"""Research tools.

Thin wrappers over Tavily (web search + content extraction) and our own trusted
knowledge base. Tavily clients are built lazily so importing this module never
fails when ``TAVILY_API_KEY`` is unset (e.g. during unit tests that mock these
functions).
"""

from functools import lru_cache
from typing import Any

from app.config import settings
from app.rag.retriever import retrieve_trusted


@lru_cache(maxsize=1)
def _search_tool():
    from langchain_tavily import TavilySearch

    return TavilySearch(max_results=settings.tavily_max_results)


@lru_cache(maxsize=1)
def _extract_tool():
    from langchain_tavily import TavilyExtract

    return TavilyExtract()


def web_search(query: str) -> list[dict[str, Any]]:
    """Search the web for a query; return normalized result dicts."""
    raw = _search_tool().invoke({"query": query})
    results = raw.get("results", []) if isinstance(raw, dict) else []
    normalized = []
    for item in results:
        normalized.append(
            {
                "query": query,
                "url": item.get("url", ""),
                "title": item.get("title", ""),
                "content": item.get("content", ""),
                "score": item.get("score"),
            }
        )
    return normalized


def extract_urls(urls: list[str]) -> list[dict[str, Any]]:
    """Fetch full page content for a list of URLs."""
    if not urls:
        return []
    raw = _extract_tool().invoke({"urls": urls})
    results = raw.get("results", []) if isinstance(raw, dict) else []
    return [
        {
            "url": item.get("url", ""),
            "content": item.get("raw_content", "") or "",
        }
        for item in results
    ]


def internal_kb_search(query: str, k: int = 3) -> list[dict[str, Any]]:
    """Search our trusted runbooks so the briefing can note existing coverage."""
    return retrieve_trusted(query, k=k)
