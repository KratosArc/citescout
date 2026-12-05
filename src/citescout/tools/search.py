from tavily import TavilyClient

from ..config import settings


def web_search(query: str, max_results: int = 3) -> list[dict]:
    """Tavily search. Har result: title, url, content (snippet)"""
    client  = TavilyClient(api_key=settings.tavily_api_key)
    response = client.search(
        query=query,
        max_results=max_results,
        search_depth="basic",
    )
    return response.get("results",[])
