"""
Jarvis AI Agent - Tool Router
==============================
Routes tool calls to appropriate handlers.
"""

from tools import filesystem, browser, web_search
from agent.confirmation import confirmation_manager
import time
import concurrent.futures
from config import config
from tools.metrics import metrics


def get_all_tools() -> list[dict]:
    """Get all available tool definitions for the LLM."""
    tools = []
    tools.extend(filesystem.get_tool_definitions())
    tools.extend(browser.get_tool_definitions())
    tools.extend(web_search.get_tool_definitions())
    return tools


def get_tool_module(tool_name: str):
    """Get the module that contains a tool."""
    if tool_name in filesystem.TOOL_EXECUTORS:
        return filesystem
    elif tool_name in browser.TOOL_EXECUTORS:
        return browser
    elif tool_name in web_search.TOOL_EXECUTORS:
        return web_search
    return None


def execute_tool(tool_name: str, arguments: dict, ask_confirmation: bool = True) -> str:
    """
    Execute a tool by name with arguments.
    
    Args:
        tool_name: Name of the tool to execute
        arguments: Arguments for the tool
        ask_confirmation: Whether to ask for user confirmation on dangerous ops
        
    Returns:
        Result of the tool execution
    """
    # Check if confirmation is needed
    if ask_confirmation and confirmation_manager.is_dangerous(tool_name):
        description = confirmation_manager.get_operation_description(tool_name, arguments)
        confirmed = confirmation_manager.request_confirmation(
            tool_name=tool_name,
            details=arguments,
            description=description
        )
        if not confirmed:
            return f"Operation '{tool_name}' was cancelled by user."
    
    # Find and execute the tool
    module = get_tool_module(tool_name)
    if module is None:
        return f"Error: Unknown tool '{tool_name}'"
    
    start_time = time.time()
    success = False
    try:
        # Use ThreadPoolExecutor for timeout support (Windows compatible)
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(module.execute_tool, tool_name, **arguments)
            result = future.result(timeout=config.TOOL_TIMEOUT)
            success = True
            return result
    except concurrent.futures.TimeoutError:
        return f"⏱️ Tool execution timeout after {config.TOOL_TIMEOUT}s"
    except Exception as e:
        return f"Error executing tool '{tool_name}': {str(e)}"
    finally:
        duration = time.time() - start_time
        metrics.record_call(tool_name, duration, success)


def get_tool_categories() -> dict:
    """Get tools organized by category."""
    return {
        "📁 File System": list(filesystem.TOOL_EXECUTORS.keys()),
        "🌐 Browser": list(browser.TOOL_EXECUTORS.keys()),
        "🔍 Web Search": list(web_search.TOOL_EXECUTORS.keys()),
    }
