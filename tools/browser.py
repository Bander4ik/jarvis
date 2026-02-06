"""
Jarvis AI Agent - Browser Tools (IMPROVED)
================================
Tools for browser automation using Playwright.
"""

import asyncio
import atexit
from typing import Optional
from pathlib import Path
from datetime import datetime
from contextlib import asynccontextmanager


# Browser instance (initialized on demand)
_playwright = None
_browser = None
_page = None
_event_loop = None


def _get_or_create_event_loop():
    """Get or create event loop for async operations."""
    global _event_loop
    try:
        loop = asyncio.get_running_loop()
        return loop
    except RuntimeError:
        if _event_loop is None or _event_loop.is_closed():
            _event_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(_event_loop)
        return _event_loop


async def _ensure_browser():
    """Ensure browser is launched."""
    global _playwright, _browser, _page
    if _browser is None:
        from playwright.async_api import async_playwright
        _playwright = await async_playwright().start()
        _browser = await _playwright.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled']  # Hide automation
        )
        _page = await _browser.new_page()
        
        # Set realistic viewport
        await _page.set_viewport_size({"width": 1920, "height": 1080})
        
        # Set user agent to avoid detection
        await _page.set_extra_http_headers({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
    return _page


async def _cleanup_browser():
    """Clean up browser resources."""
    global _playwright, _browser, _page
    try:
        if _page:
            await _page.close()
            _page = None
        if _browser:
            await _browser.close()
            _browser = None
        if _playwright:
            await _playwright.stop()
            _playwright = None
    except Exception as e:
        print(f"Error during browser cleanup: {e}")


# Register cleanup on exit
def _cleanup_on_exit():
    """Cleanup function for atexit."""
    loop = _get_or_create_event_loop()
    if loop.is_running():
        loop.create_task(_cleanup_browser())
    else:
        loop.run_until_complete(_cleanup_browser())


atexit.register(_cleanup_on_exit)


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
                        "url": {"type": "string", "description": "The URL to open"}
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
                        "selector": {"type": "string", "description": "CSS selector of element"}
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
                        "selector": {"type": "string", "description": "CSS selector of input"},
                        "text": {"type": "string", "description": "Text to fill"}
                    },
                    "required": ["selector", "text"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "screenshot",
                "description": "Take a screenshot",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "filename": {"type": "string", "description": "Optional filename"}
                    },
                    "required": []
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "close_browser",
                "description": "Close the browser and free resources",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        }
    ]


async def _async_open_url(url: str) -> str:
    """Open a URL in the browser."""
    try:
        page = await _ensure_browser()
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        title = await page.title()
        return f"✓ Opened: {url}\nPage title: {title}"
    except asyncio.TimeoutError:
        return f"⏱️ Timeout opening URL (30s): {url}"
    except Exception as e:
        return f"❌ Error opening URL: {str(e)}"


async def _async_get_page_content() -> str:
    """Get the text content of the current page."""
    try:
        page = await _ensure_browser()
        content = await page.inner_text("body")
        # Limit content length
        if len(content) > 5000:
            content = content[:5000] + "\n\n... (content truncated for brevity)"
        return f"📄 Page content:\n\n{content}"
    except Exception as e:
        return f"❌ Error getting page content: {str(e)}"


async def _async_click(selector: str) -> str:
    """Click on an element."""
    try:
        page = await _ensure_browser()
        await page.click(selector, timeout=10000)
        return f"✓ Clicked: {selector}"
    except asyncio.TimeoutError:
        return f"⏱️ Timeout: Element not found or not clickable: {selector}"
    except Exception as e:
        return f"❌ Error clicking: {str(e)}"


async def _async_fill(selector: str, text: str) -> str:
    """Fill a form field."""
    try:
        page = await _ensure_browser()
        await page.fill(selector, text, timeout=10000)
        return f"✓ Filled '{selector}' with text"
    except asyncio.TimeoutError:
        return f"⏱️ Timeout: Field not found: {selector}"
    except Exception as e:
        return f"❌ Error filling field: {str(e)}"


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
        
        await page.screenshot(path=str(filepath), full_page=True)
        return f"✓ Screenshot saved: {filepath}"
    except Exception as e:
        return f"❌ Error taking screenshot: {str(e)}"


async def _async_close_browser() -> str:
    """Close the browser."""
    try:
        await _cleanup_browser()
        return "✓ Browser closed successfully"
    except Exception as e:
        return f"❌ Error closing browser: {str(e)}"


# Synchronous wrappers using improved event loop handling
def _run_async(coro):
    """Run async coroutine in sync context."""
    loop = _get_or_create_event_loop()
    if loop.is_running():
        # If loop is already running, create a new task
        return asyncio.run_coroutine_threadsafe(coro, loop).result()
    else:
        return loop.run_until_complete(coro)


def open_url(url: str) -> str:
    return _run_async(_async_open_url(url))

def get_page_content() -> str:
    return _run_async(_async_get_page_content())

def click(selector: str) -> str:
    return _run_async(_async_click(selector))

def fill(selector: str, text: str) -> str:
    return _run_async(_async_fill(selector, text))

def screenshot(filename: Optional[str] = None) -> str:
    return _run_async(_async_screenshot(filename))

def close_browser() -> str:
    return _run_async(_async_close_browser())


# Tool executor mapping
TOOL_EXECUTORS = {
    "open_url": open_url,
    "get_page_content": get_page_content,
    "click": click,
    "fill": fill,
    "screenshot": screenshot,
    "close_browser": close_browser,
}


def execute_tool(name: str, **kwargs) -> str:
    """Execute a browser tool by name."""
    if name not in TOOL_EXECUTORS:
        return f"❌ Error: Unknown tool: {name}"
    return TOOL_EXECUTORS[name](**kwargs)
