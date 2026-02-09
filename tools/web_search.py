"""
Jarvis AI Agent - Web Search Tools
===================================
Web search using DuckDuckGo (free, no API key required).
"""

from ddgs import DDGS
import httpx
from typing import Optional
from tools.cache import cached


def get_tool_definitions() -> list[dict]:
    """Get tool definitions for the LLM."""
    return [
        {
            "type": "function",
            "function": {
                "name": "web_search",
                "description": "Search the web for information using DuckDuckGo",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query"
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum number of results"
                        }
                    },
                    "required": ["query"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "fetch_url",
                "description": "Fetch and extract text content from a URL",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "The URL to fetch"
                        }
                    },
                    "required": ["url"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "news_search",
                "description": "Search for recent news articles",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The news search query"
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Maximum number of results"
                        }
                    },
                    "required": ["query"]
                }
            }
        }
    ]


@cached(ttl=3600)
def web_search(query: str, max_results: int = 5) -> str:
    """
    Search the web using DuckDuckGo.
    
    Args:
        query: Search query
        max_results: Maximum number of results
        
    Returns:
        Formatted search results
    """
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        
        if not results:
            return f"No results found for: {query}"
        
        output = [f"Search results for: '{query}'\n"]
        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            url = result.get("href", "")
            body = result.get("body", "")
            
            output.append(f"{i}. **{title}**")
            output.append(f"   URL: {url}")
            output.append(f"   {body[:200]}..." if len(body) > 200 else f"   {body}")
            output.append("")
        
        return "\n".join(output)
    except Exception as e:
        return f"Error searching web: {str(e)}"


def fetch_url(url: str) -> str:
    """
    Fetch and extract text content from a URL.
    
    Args:
        url: URL to fetch
        
    Returns:
        Text content from the URL
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        with httpx.Client(timeout=30, follow_redirects=True) as client:
            response = client.get(url, headers=headers)
            response.raise_for_status()
        
        content_type = response.headers.get("content-type", "")
        
        if "text/html" in content_type:
            # Simple HTML to text extraction
            from html.parser import HTMLParser
            
            class TextExtractor(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.text = []
                    self.skip = False
                    
                def handle_starttag(self, tag, attrs):
                    if tag in ("script", "style", "nav", "header", "footer"):
                        self.skip = True
                        
                def handle_endtag(self, tag):
                    if tag in ("script", "style", "nav", "header", "footer"):
                        self.skip = False
                        
                def handle_data(self, data):
                    if not self.skip:
                        text = data.strip()
                        if text:
                            self.text.append(text)
            
            parser = TextExtractor()
            parser.feed(response.text)
            content = " ".join(parser.text)
        else:
            content = response.text
        
        # Limit content length
        if len(content) > 3000:
            content = content[:3000] + "\n\n... (content truncated)"
        
        return f"Content from {url}:\n\n{content}"
    except Exception as e:
        return f"Error fetching URL: {str(e)}"


def news_search(query: str, max_results: int = 5) -> str:
    """
    Search for recent news articles.
    
    Args:
        query: News search query
        max_results: Maximum number of results
        
    Returns:
        Formatted news results
    """
    try:
        with DDGS() as ddgs:
            results = list(ddgs.news(query, max_results=max_results))
        
        if not results:
            return f"No news found for: {query}"
        
        output = [f"News results for: '{query}'\n"]
        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            url = result.get("url", "")
            body = result.get("body", "")
            date = result.get("date", "")
            source = result.get("source", "")
            
            output.append(f"{i}. **{title}**")
            if source:
                output.append(f"   Source: {source} | Date: {date}")
            output.append(f"   URL: {url}")
            output.append(f"   {body[:200]}..." if len(body) > 200 else f"   {body}")
            output.append("")
        
        return "\n".join(output)
    except Exception as e:
        return f"Error searching news: {str(e)}"


# Tool executor mapping
TOOL_EXECUTORS = {
    "web_search": web_search,
    "fetch_url": fetch_url,
    "news_search": news_search,
}


def execute_tool(name: str, **kwargs) -> str:
    """Execute a web search tool by name."""
    if name not in TOOL_EXECUTORS:
        return f"Error: Unknown tool: {name}"
    return TOOL_EXECUTORS[name](**kwargs)
