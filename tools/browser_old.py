"""
Jarvis AI Agent - Browser Tools
================================
Tools for browser automation using Playwright.
"""

import asyncio
from typing import Optional
from pathlib import Path
from datetime import datetime


# Browser instance (initialized on demand)
_browser = None
_page = None


def get_tool_definitions() -> list[dict]:
    """Get tool definitions for the LLM."""
    return [
        {
            "type": "function",
            "function": {
                "name": "open_url",
                "description": "Open a URL in the browser",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "The URL to open"
                        }
                    },
                    "required": ["url"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_page_content",
                "description": "Get the text content of the current page",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "click",
                "description": "Click on an element on the page",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "selector": {
                            "type": "string",
                            "description": "CSS selector or text of the element to click"
                        }
                    },
                    "required": ["selector"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "fill",
                "description": "Fill a form field with text",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "selector": {
                            "type": "string",
                            "description": "CSS selector of the input field"
                        },
                        "text": {
                            "type": "string",
                            "description": "Text to fill in"
                        }
                    },
                    "required": ["selector", "text"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "screenshot",
                "description": "Take a screenshot of the current page",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filename": {
                            "type": "string",
                            "description": "Optional filename for the screenshot"
                        }
                    },
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "go_back",
                "description": "Go back to the previous page",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "go_forward",
                "description": "Go forward to the next page",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "reload_page",
                "description": "Reload the current page",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_current_url",
                "description": "Get the current page URL",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "execute_javascript",
                "description": "Execute JavaScript code on the page",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string",
                            "description": "JavaScript code to execute"
                        }
                    },
                    "required": ["code"]
                }
            }
        }
    ]


async def _ensure_browser():
    """Ensure browser is launched."""
    global _browser, _page
    if _browser is None:
        from playwright.async_api import async_playwright
        playwright = await async_playwright().start()
        _browser = await playwright.chromium.launch(headless=False)
        _page = await _browser.new_page()
    return _page


async def _async_open_url(url: str) -> str:
    """Open a URL in the browser."""
    try:
        page = await _ensure_browser()
        await page.goto(url, wait_until="domcontentloaded")
        title = await page.title()
        return f"Opened: {url}\nPage title: {title}"
    except Exception as e:
        return f"Error opening URL: {str(e)}"


async def _async_get_page_content() -> str:
    """Get the text content of the current page."""
    try:
        page = await _ensure_browser()
        content = await page.inner_text("body")
        # Limit content length
        if len(content) > 3000:
            content = content[:3000] + "\n\n... (content truncated)"
        return f"Page content:\n\n{content}"
    except Exception as e:
        return f"Error getting page content: {str(e)}"


async def _async_click(selector: str) -> str:
    """Click on an element."""
    try:
        page = await _ensure_browser()
        await page.click(selector)
        return f"Clicked on: {selector}"
    except Exception as e:
        return f"Error clicking: {str(e)}"


async def _async_fill(selector: str, text: str) -> str:
    """Fill a form field."""
    try:
        page = await _ensure_browser()
        await page.fill(selector, text)
        return f"Filled '{selector}' with text"
    except Exception as e:
        return f"Error filling field: {str(e)}"


async def _async_screenshot(filename: Optional[str] = None) -> str:
    """Take a screenshot."""
    try:
        page = await _ensure_browser()
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
        
        screenshots_dir = Path(__file__).parent.parent / "screenshots"
        screenshots_dir.mkdir(exist_ok=True)
        filepath = screenshots_dir / filename
        
        await page.screenshot(path=str(filepath))
        return f"Screenshot saved: {filepath}"
    except Exception as e:
        return f"Error taking screenshot: {str(e)}"


async def _async_go_back() -> str:
    """Go back to the previous page."""
    try:
        page = await _ensure_browser()
        await page.go_back()
        return f"Navigated back. Current URL: {page.url}"
    except Exception as e:
        return f"Error going back: {str(e)}"


async def _async_go_forward() -> str:
    """Go forward to the next page."""
    try:
        page = await _ensure_browser()
        await page.go_forward()
        return f"Navigated forward. Current URL: {page.url}"
    except Exception as e:
        return f"Error going forward: {str(e)}"


async def _async_reload() -> str:
    """Reload the current page."""
    try:
        page = await _ensure_browser()
        await page.reload()
        return f"Page reloaded. URL: {page.url}"
    except Exception as e:
        return f"Error reloading: {str(e)}"


async def _async_get_current_url() -> str:
    """Get the current URL."""
    try:
        page = await _ensure_browser()
        return f"Current URL: {page.url}"
    except Exception as e:
        return f"Error getting URL: {str(e)}"


async def _async_execute_javascript(code: str) -> str:
    """Execute JavaScript on the page."""
    try:
        page = await _ensure_browser()
        result = await page.evaluate(code)
        return f"JavaScript executed. Result: {result}"
    except Exception as e:
        return f"Error executing JavaScript: {str(e)}"


# Synchronous wrappers
def open_url(url: str) -> str:
    return asyncio.get_event_loop().run_until_complete(_async_open_url(url))

def get_page_content() -> str:
    return asyncio.get_event_loop().run_until_complete(_async_get_page_content())

def click(selector: str) -> str:
    return asyncio.get_event_loop().run_until_complete(_async_click(selector))

def fill(selector: str, text: str) -> str:
    return asyncio.get_event_loop().run_until_complete(_async_fill(selector, text))

def screenshot(filename: Optional[str] = None) -> str:
    return asyncio.get_event_loop().run_until_complete(_async_screenshot(filename))

def go_back() -> str:
    return asyncio.get_event_loop().run_until_complete(_async_go_back())

def go_forward() -> str:
    return asyncio.get_event_loop().run_until_complete(_async_go_forward())

def reload_page() -> str:
    return asyncio.get_event_loop().run_until_complete(_async_reload())

def get_current_url() -> str:
    return asyncio.get_event_loop().run_until_complete(_async_get_current_url())

def execute_javascript(code: str) -> str:
    return asyncio.get_event_loop().run_until_complete(_async_execute_javascript(code))


# Tool executor mapping
TOOL_EXECUTORS = {
    "open_url": open_url,
    "get_page_content": get_page_content,
    "click": click,
    "fill": fill,
    "screenshot": screenshot,
    "go_back": go_back,
    "go_forward": go_forward,
    "reload_page": reload_page,
    "get_current_url": get_current_url,
    "execute_javascript": execute_javascript,
}


def execute_tool(name: str, **kwargs) -> str:
    """Execute a browser tool by name."""
    if name not in TOOL_EXECUTORS:
        return f"Error: Unknown tool: {name}"
    return TOOL_EXECUTORS[name](**kwargs)
