# computer-agent-local/tools/browser.py
"""
Web search tool using DuckDuckGo (no API key required).
Returns JSON so the agent can index result['url'], result['title'], result['body'].
"""

import json
import logging
from smolagents import Tool

logger = logging.getLogger(__name__)


class WebSearchTool(Tool):
    """
    Searches the web using DuckDuckGo and returns results as a JSON string.
    """

    name = "web_search"
    description = """
    Searches the web via DuckDuckGo. Returns a JSON string. You MUST parse it with json.loads().
    Each item in the list has ONLY these keys: "title", "url", "body" (no "question" or "answer").
    Example: results = json.loads(web_search(query="AI news", max_results=5))
    Then: for r in results: open_url(r["url"]) to open links in the browser.
    """
    inputs = {
        "query": {
            "type": "string",
            "description": "The search query (e.g. 'latest AI news', 'Python tutorial').",
        },
        "max_results": {
            "type": "integer",
            "description": "Maximum number of results to return (default 5, max 10).",
            "nullable": True,
        },
    }
    output_type = "string"

    def forward(self, query: str, max_results: int = 5) -> str:
        try:
            from duckduckgo_search import DDGS

            if not query or not str(query).strip():
                return json.dumps([])
            n = 5 if max_results is None else min(max(1, int(max_results)), 10)
            with DDGS() as ddgs:
                raw = list(ddgs.text(str(query).strip(), max_results=n))
            if not raw:
                return json.dumps([])
            # Normalize to list of dicts with "title", "url", "body" for result["url"] etc.
            results = []
            for r in raw:
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("href", r.get("url", "")),
                    "body": r.get("body", ""),
                })
            out = json.dumps(results)
            logger.info("Web search for '%s' returned %d results", query, len(results))
            return out
        except Exception as e:
            logger.exception("web_search failed: %s", e)
            return json.dumps([])


def get_browser_tools():
    """Return list of browser/search tool instances."""
    return [WebSearchTool()]
