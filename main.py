"""
Jarvis AI Agent - Main Entry Point
===================================
Console interface for interacting with Jarvis.
"""

import sys
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.table import Table
from agent.core import JarvisAgent
from tools.router import get_tool_categories
from config import config

console = Console()


def print_welcome():
    """Print welcome message."""
    console.print()
    console.print(Panel(
        "[bold cyan]🤖 JARVIS AI Agent[/bold cyan]\n\n"
        "Ваш персональний AI асистент з доступом до:\n"
        "  • 📁 Файлової системи\n"
        "  • 🌐 Браузера Chrome\n"
        "  • 🔍 Веб-пошуку\n\n"
        "[dim]Введіть /help для списку команд[/dim]",
        title="👋 Ласкаво просимо!",
        border_style="cyan"
    ))
    console.print()


def print_help():
    """Print help message."""
    console.print()
    console.print("[bold cyan]📖 Доступні команди:[/bold cyan]\n")
    
    commands = Table(show_header=False, box=None)
    commands.add_column("Command", style="bold yellow")
    commands.add_column("Description")
    
    commands.add_row("/help", "Показати цю довідку")
    commands.add_row("/tools", "Показати всі доступні інструменти")
    commands.add_row("/clear", "Очистити історію розмови")
    commands.add_row("/stats", "Показати статистику розмови")
    commands.add_row("/save", "Зберегти розмову у файл")
    commands.add_row("/exit", "Вийти з програми")
    
    console.print(commands)
    console.print()


def print_tools():
    """Print available tools."""
    console.print()
    console.print("[bold cyan]🛠️ Доступні інструменти:[/bold cyan]\n")
    
    categories = get_tool_categories()
    for category, tools in categories.items():
        console.print(f"[bold]{category}[/bold]")
        for tool in tools:
            console.print(f"  • {tool}")
        console.print()


def main():
    """Main entry point."""
    # Validate configuration
    try:
        config.validate()
    except ValueError as e:
        console.print(f"[bold red]❌ Configuration Error:[/bold red] {e}")
        console.print("\nПеревірте файл .env та переконайтеся, що GROQ_API_KEY встановлено.")
        sys.exit(1)
    
    # Print welcome message
    print_welcome()
    
    # Create agent
    agent = JarvisAgent()
    
    # Main conversation loop
    while True:
        try:
            # Get user input
            user_input = Prompt.ask("\n[bold green]Ви[/bold green]")
            
            # Handle empty input
            if not user_input.strip():
                continue
            
            # Handle commands
            if user_input.startswith("/"):
                command = user_input.lower().strip()
                
                if command == "/exit" or command == "/quit":
                    console.print("\n[cyan]👋 До побачення![/cyan]\n")
                    break
                elif command == "/help":
                    print_help()
                elif command == "/tools":
                    print_tools()
                elif command == "/clear":
                    agent.reset_conversation()
                    console.print("[green]✓ Історію розмови очищено[/green]")
                elif command == "/stats":
                    stats = agent.get_conversation_stats()
                    console.print(f"[dim]Повідомлень: {stats['messages']}, Токенів: ~{stats['estimated_tokens']}[/dim]")
                elif command == "/save":
                    path = agent.conversation.save_to_file()
                    console.print(f"[green]✓ Розмову збережено: {path}[/green]")
                else:
                    console.print(f"[yellow]Невідома команда: {command}[/yellow]")
                continue
            
            # Process message with agent
            console.print()
            with console.status("[bold cyan]Jarvis думає...[/bold cyan]"):
                response = agent.process_message(user_input)
            
            # Print response
            console.print(Panel(
                Markdown(response),
                title="[bold cyan]🤖 Jarvis[/bold cyan]",
                border_style="cyan"
            ))
            
        except KeyboardInterrupt:
            console.print("\n\n[cyan]👋 До побачення![/cyan]\n")
            break
        except Exception as e:
            console.print(f"\n[bold red]❌ Помилка:[/bold red] {e}")
            console.print("[dim]Спробуйте ще раз або введіть /help[/dim]")


if __name__ == "__main__":
    main()
