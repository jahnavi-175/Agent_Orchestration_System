"""
Tool 1: Web Search

Uses the `ddgs` package (DuckDuckGo search) so you don't need to manage a
paid search API key for the demo. Swap in Tavily/SerpAPI/Brave later if
you want higher-quality results — just keep the same function signature
and TOOL_SCHEMA shape.
"""
from ddgs import DDGS


def web_search(query: str, max_results: int = 5) -> str:
    """Search the web and return a formatted string of results."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        if not results:
            return "No results found."
        formatted = []
        for i, r in enumerate(results, 1):
            title = r.get("title", "Untitled")
            body = r.get("body", "")
            href = r.get("href", "")
            formatted.append(f"{i}. {title}\n   {body}\n   Source: {href}")
        return "\n\n".join(formatted)
    except Exception as e:
        return f"Search error: {e}"


# Anthropic tool-use schema for this function
TOOL_SCHEMA = {
    "name": "web_search",
    "description": (
        "Search the web for information on a given query. Returns a list "
        "of results, each with a title, a short snippet, and a source URL."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "The search query"},
            "max_results": {
                "type": "integer",
                "description": "Number of results to return (default 5)",
            },
        },
        "required": ["query"],
    },
}
