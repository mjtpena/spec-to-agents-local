# Copyright (c) Microsoft. All rights reserved.

"""Tests for DuckDuckGo Web Search tool."""

from unittest.mock import MagicMock, patch

import pytest


def test_web_search_success():
    """Test successful web search with results."""
    from spec_to_agents.tools.web_search import web_search

    mock_results = [
        {
            "title": "Microsoft Agent Framework",
            "body": "Build intelligent multi-agent systems.",
            "href": "https://github.com/microsoft/agent-framework",
        },
        {
            "title": "Agent Framework Docs",
            "body": "Documentation for the Microsoft Agent Framework.",
            "href": "https://docs.microsoft.com/agent-framework",
        },
    ]

    with patch("spec_to_agents.tools.web_search.DDGS") as mock_ddgs:
        mock_instance = MagicMock()
        mock_instance.text.return_value = mock_results
        mock_instance.__enter__ = MagicMock(return_value=mock_instance)
        mock_instance.__exit__ = MagicMock(return_value=None)
        mock_ddgs.return_value = mock_instance

        result = web_search("Microsoft Agent Framework")

    assert "Found 2 results" in result
    assert "Microsoft Agent Framework" in result
    assert "github.com/microsoft/agent-framework" in result


def test_web_search_no_results():
    """Test web search with no results."""
    from spec_to_agents.tools.web_search import web_search

    with patch("spec_to_agents.tools.web_search.DDGS") as mock_ddgs:
        mock_instance = MagicMock()
        mock_instance.text.return_value = []
        mock_instance.__enter__ = MagicMock(return_value=mock_instance)
        mock_instance.__exit__ = MagicMock(return_value=None)
        mock_ddgs.return_value = mock_instance

        result = web_search("xyzabc123nonexistent")

    assert "No results found" in result
    assert "xyzabc123nonexistent" in result


def test_web_search_with_custom_max_results():
    """Test web search with custom max_results parameter."""
    from spec_to_agents.tools.web_search import web_search

    mock_results = [
        {"title": f"Result {i}", "body": f"Body {i}", "href": f"https://example.com/{i}"}
        for i in range(5)
    ]

    with patch("spec_to_agents.tools.web_search.DDGS") as mock_ddgs:
        mock_instance = MagicMock()
        mock_instance.text.return_value = mock_results
        mock_instance.__enter__ = MagicMock(return_value=mock_instance)
        mock_instance.__exit__ = MagicMock(return_value=None)
        mock_ddgs.return_value = mock_instance

        result = web_search("test query", max_results=5)

    assert "Found 5 results" in result
    # Verify text() was called with correct max_results
    mock_instance.text.assert_called_once_with("test query", max_results=5)


def test_web_search_api_error():
    """Test web search handles API errors gracefully."""
    from spec_to_agents.tools.web_search import web_search

    with patch("spec_to_agents.tools.web_search.DDGS") as mock_ddgs:
        mock_instance = MagicMock()
        mock_instance.text.side_effect = Exception("Rate limit exceeded")
        mock_instance.__enter__ = MagicMock(return_value=mock_instance)
        mock_instance.__exit__ = MagicMock(return_value=None)
        mock_ddgs.return_value = mock_instance

        result = web_search("test query")

    assert "Error performing web search" in result
    assert "Exception" in result
    assert "Rate limit exceeded" in result


def test_web_search_formatting():
    """Test that results are properly formatted for LM consumption."""
    from spec_to_agents.tools.web_search import web_search

    mock_results = [
        {
            "title": "Test Result",
            "body": "This is a test snippet.",
            "href": "https://example.com/test",
        }
    ]

    with patch("spec_to_agents.tools.web_search.DDGS") as mock_ddgs:
        mock_instance = MagicMock()
        mock_instance.text.return_value = mock_results
        mock_instance.__enter__ = MagicMock(return_value=mock_instance)
        mock_instance.__exit__ = MagicMock(return_value=None)
        mock_ddgs.return_value = mock_instance

        result = web_search("test")

    # Check formatting structure
    assert "Found 1 results" in result
    assert "**Test Result**" in result
    assert "This is a test snippet." in result
    assert "URL: https://example.com/test" in result


def test_web_search_result_numbering():
    """Test that results are properly numbered starting from 1."""
    from spec_to_agents.tools.web_search import web_search

    mock_results = [
        {"title": "Result One", "body": "First result snippet.", "href": "https://example.com/1"},
        {"title": "Result Two", "body": "Second result snippet.", "href": "https://example.com/2"},
    ]

    with patch("spec_to_agents.tools.web_search.DDGS") as mock_ddgs:
        mock_instance = MagicMock()
        mock_instance.text.return_value = mock_results
        mock_instance.__enter__ = MagicMock(return_value=mock_instance)
        mock_instance.__exit__ = MagicMock(return_value=None)
        mock_ddgs.return_value = mock_instance

        result = web_search("test")

    assert "1. " in result
    assert "2. " in result
    # Should not have 0. or 3. since we have 2 results
    assert "0. " not in result
    assert "3. " not in result


def test_web_search_handles_missing_fields():
    """Test that web search handles results with missing fields gracefully."""
    from spec_to_agents.tools.web_search import web_search

    # Result with missing fields
    mock_results = [
        {"title": "Only Title"},  # Missing body and href
        {"body": "Only Body"},  # Missing title and href
        {},  # All fields missing
    ]

    with patch("spec_to_agents.tools.web_search.DDGS") as mock_ddgs:
        mock_instance = MagicMock()
        mock_instance.text.return_value = mock_results
        mock_instance.__enter__ = MagicMock(return_value=mock_instance)
        mock_instance.__exit__ = MagicMock(return_value=None)
        mock_ddgs.return_value = mock_instance

        result = web_search("test")

    # Should not raise an error
    assert "Found 3 results" in result
    assert "Only Title" in result
    assert "Only Body" in result
    # Should have fallbacks for missing fields
    assert "No title" in result or "No description" in result or "No URL" in result


def test_web_search_default_max_results():
    """Test that default max_results is 10."""
    from spec_to_agents.tools.web_search import web_search

    with patch("spec_to_agents.tools.web_search.DDGS") as mock_ddgs:
        mock_instance = MagicMock()
        mock_instance.text.return_value = []
        mock_instance.__enter__ = MagicMock(return_value=mock_instance)
        mock_instance.__exit__ = MagicMock(return_value=None)
        mock_ddgs.return_value = mock_instance

        web_search("test query")

    # Verify default max_results=10 was used
    mock_instance.text.assert_called_once_with("test query", max_results=10)
