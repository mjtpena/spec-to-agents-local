# Copyright (c) Microsoft. All rights reserved.

"""Web Search tool using DuckDuckGo (free, no API key required)."""

from typing import Annotated

from agent_framework import ai_function
from duckduckgo_search import DDGS
from pydantic import Field


@ai_function  # type: ignore[arg-type]
def web_search(
    query: Annotated[str, Field(description="Search query to find information on the web")],
    max_results: Annotated[int, Field(description="Maximum number of results to return")] = 10,
) -> str:
    """
    Search the web using DuckDuckGo and return formatted results.

    Parameters
    ----------
    query : str
        The search query string
    max_results : int, optional
        Maximum number of results to return, by default 10

    Returns
    -------
    str
        Formatted search results with titles, snippets, and URLs, or error message

    Notes
    -----
    Uses DuckDuckGo search which is free and requires no API key.
    Results are formatted for language model consumption with clear structure:
    - Result count at top
    - Numbered results
    - Title, snippet/body, and URL for each result
    """
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))

        if not results:
            return f"No results found for query: {query}"

        # Format results for LLM consumption
        formatted_results = [f"Found {len(results)} results for '{query}':\n"]

        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            body = result.get("body", "No description")
            url = result.get("href", "No URL")

            formatted_results.append(
                f"{i}. **{title}**\n"
                f"   {body}\n"
                f"   URL: {url}\n"
            )

        return "\n".join(formatted_results)

    except Exception as e:
        error_type = type(e).__name__
        return f"Error performing web search: {error_type} - {e!s}"


__all__ = ["web_search"]
