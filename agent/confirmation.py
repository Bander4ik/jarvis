"""
Jarvis AI Agent - Confirmation System
=====================================
Handles user confirmation for dangerous operations.
"""

from config import config
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm

console = Console()


class ConfirmationManager:
    """Manages user confirmations for dangerous operations."""
    
    def __init__(self):
        """Initialize confirmation manager."""
        self.dangerous_ops = set(config.DANGEROUS_OPERATIONS)
        self.pending_confirmation: dict = {}
    
    def is_dangerous(self, tool_name: str) -> bool:
        """
        Check if a tool operation requires user confirmation.
        
        Args:
            tool_name: Name of the tool/operation
            
        Returns:
            True if the operation requires confirmation
        """
        return tool_name in self.dangerous_ops
    
    def request_confirmation(
        self,
        tool_name: str,
        details: dict,
        description: str
    ) -> bool:
        """
        Request user confirmation for a dangerous operation.
        
        Args:
            tool_name: Name of the tool being called
            details: Details/arguments of the operation
            description: Human-readable description of what will happen
            
        Returns:
            True if user confirms, False otherwise
        """
        # Format the details nicely
        details_str = "\n".join(
            f"  • {key}: {value}" 
            for key, value in details.items()
        )
        
        # Show confirmation panel
        console.print()
        console.print(Panel(
            f"[bold yellow]⚠️ Запит на підтвердження[/bold yellow]\n\n"
            f"[bold]Операція:[/bold] {tool_name}\n\n"
            f"[bold]Опис:[/bold] {description}\n\n"
            f"[bold]Деталі:[/bold]\n{details_str}",
            title="🔒 Підтвердження",
            border_style="yellow"
        ))
        
        # Ask for confirmation
        confirmed = Confirm.ask(
            "[bold cyan]Дозволити цю операцію?[/bold cyan]",
            default=False
        )
        
        if confirmed:
            console.print("[green]✓ Операцію підтверджено[/green]\n")
        else:
            console.print("[red]✗ Операцію скасовано[/red]\n")
        
        return confirmed
    
    def get_operation_description(self, tool_name: str, args: dict) -> str:
        """
        Generate a human-readable description of an operation.
        
        Args:
            tool_name: Name of the tool
            args: Arguments for the tool
            
        Returns:
            Human-readable description
        """
        descriptions = {
            "write_file": lambda a: f"Записати дані у файл: {a.get('path', 'unknown')}",
            "delete_file": lambda a: f"Видалити файл: {a.get('path', 'unknown')}",
            "move_file": lambda a: f"Перемістити файл з {a.get('source', 'unknown')} до {a.get('destination', 'unknown')}",
            "create_directory": lambda a: f"Створити папку: {a.get('path', 'unknown')}",
            "click": lambda a: f"Клікнути на елемент: {a.get('selector', 'unknown')}",
            "fill": lambda a: f"Заповнити поле {a.get('selector', 'unknown')} текстом",
            "execute_javascript": lambda a: f"Виконати JavaScript код у браузері",
            "keypress": lambda a: f"Натиснути клавішу: {a.get('key', 'unknown')}",
        }
        
        if tool_name in descriptions:
            return descriptions[tool_name](args)
        
        return f"Виконати операцію: {tool_name}"


# Create global confirmation manager instance
confirmation_manager = ConfirmationManager()
