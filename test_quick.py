"""
Quick test script for Jarvis AI Agent.
Run: python test_quick.py
"""

import sys
sys.path.insert(0, '.')

from rich.console import Console
from rich.panel import Panel

console = Console()

def test_config():
    """Test configuration loading."""
    console.print("\n[bold cyan]1. Testing Configuration...[/bold cyan]")
    try:
        from config import config
        config.validate()
        console.print(f"[green]✓ Configuration loaded successfully[/green]")
        console.print(f"  Provider: {config.LLM_PROVIDER}")
        console.print(f"  Model: {config.LLM_MODEL}")
        
        if config.LLM_PROVIDER == "gemini":
            assert config.GEMINI_API_KEY, "GEMINI_API_KEY not set"
        else:
            assert config.GROQ_API_KEY, "GROQ_API_KEY not set"
            
        return True
    except Exception as e:
        console.print(f"[red]✗ Configuration error: {e}[/red]")
        return False

def test_llm():
    """Test LLM connection."""
    console.print("\n[bold cyan]2. Testing LLM Connection...[/bold cyan]")
    try:
        from agent.llm import LLMClient
        client = LLMClient()
        
        response = client.create_completion(
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Say 'Hello, I am Jarvis!' in Ukrainian."}
            ]
        )
        
        content = client.get_response_content(response)
        console.print("[green]✓ LLM connection successful[/green]")
        console.print(f"  Response: {content}")
        return True
    except Exception as e:
        console.print(f"[red]✗ LLM error: {e}[/red]")
        return False

def test_filesystem():
    """Test file system tools."""
    console.print("\n[bold cyan]3. Testing File System Tools...[/bold cyan]")
    try:
        from tools import filesystem
        
        # Test list directory
        result = filesystem.list_directory(".")
        assert "Contents of" in result
        console.print("[green]✓ list_directory works[/green]")
        
        # Test write and read
        test_file = "test_jarvis_temp.txt"
        write_result = filesystem.write_file(test_file, "Hello from Jarvis!")
        assert "Successfully" in write_result
        console.print("[green]✓ write_file works[/green]")
        
        read_result = filesystem.read_file(test_file)
        assert "Hello from Jarvis!" in read_result
        console.print("[green]✓ read_file works[/green]")
        
        # Cleanup
        filesystem.delete_file(test_file)
        console.print("[green]✓ delete_file works[/green]")
        
        return True
    except Exception as e:
        console.print(f"[red]✗ File system error: {e}[/red]")
        return False

def test_web_search():
    """Test web search tools."""
    console.print("\n[bold cyan]4. Testing Web Search...[/bold cyan]")
    try:
        from tools import web_search
        
        result = web_search.web_search("Python programming", max_results=2)
        assert "Search results" in result or "Python" in result
        console.print("[green]✓ web_search works[/green]")
        console.print(f"  Found results for 'Python programming'")
        return True
    except Exception as e:
        console.print(f"[red]✗ Web search error: {e}[/red]")
        return False

def test_tool_router():
    """Test tool routing."""
    console.print("\n[bold cyan]5. Testing Tool Router...[/bold cyan]")
    try:
        from tools.router import get_all_tools, get_tool_categories
        
        tools = get_all_tools()
        assert len(tools) > 0
        console.print(f"[green]✓ Tool router works ({len(tools)} tools available)[/green]")
        
        categories = get_tool_categories()
        for cat, tools in categories.items():
            console.print(f"  {cat}: {len(tools)} tools")
        
        return True
    except Exception as e:
        console.print(f"[red]✗ Tool router error: {e}[/red]")
        return False

def main():
    """Run all tests."""
    console.print(Panel(
        "[bold]🧪 Jarvis AI Agent - Quick Test[/bold]",
        border_style="cyan"
    ))
    
    tests = [
        test_config,
        test_llm,
        test_filesystem,
        test_web_search,
        test_tool_router,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            console.print(f"[red]✗ Test crashed: {e}[/red]")
            failed += 1
    
    console.print("\n" + "="*50)
    console.print(f"\n[bold]Results: {passed} passed, {failed} failed[/bold]")
    
    if failed == 0:
        console.print(Panel(
            "[bold green]✓ All tests passed! Jarvis is ready.[/bold green]\n\n"
            "Run [bold]python main.py[/bold] to start the agent.",
            border_style="green"
        ))
    else:
        console.print(Panel(
            f"[bold red]✗ {failed} test(s) failed[/bold red]",
            border_style="red"
        ))
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
