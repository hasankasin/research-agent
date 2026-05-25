"""Web search tool wrappers."""
import os
from typing import List

from tavily import TavilyClient


def web_search(query: str, max_results: int = 5) -> List[dict]:
    """Run a web search via Tavily."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        # Stub mode for testing without API key
        return [{
            "title": f"Sample result for: {query}",
            "url": "https://example.com",
            "content": f"This is a placeholder result. Set TAVILY_API_KEY for real search.",
        }]
    
    client = TavilyClient(api_key=api_key)
    response = client.search(query=query, max_results=max_results, search_depth="advanced")
    
    return [{
        "title": r.get("title", ""),
        "url": r.get("url", ""),
        "content": r.get("content", "")[:1500],  # truncate to manage tokens
    } for r in response.get("results", [])]
