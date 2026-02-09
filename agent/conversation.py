"""
Jarvis AI Agent - Conversation Management
==========================================
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Optional
from config import config


class ConversationManager:
    """Manages conversation history for the AI agent."""
    
    # Maximum number of messages to keep in history (excluding system prompt)
    MAX_MESSAGES: int = 30
    # Maximum characters for a single tool result content before truncation
    MAX_CONTENT_LENGTH: int = 8000
    
    def __init__(self):
        """Initialize conversation manager with system prompt."""
        self.messages: list[dict] = []
        self.reset()
    
    def reset(self):
        """Reset conversation to initial state with system prompt."""
        self.messages = [
            {
                "role": "system",
                "content": config.SYSTEM_PROMPT
            }
        ]
    
    def add_user_message(self, content: str) -> dict:
        """Add a user message to the conversation."""
        message = {"role": "user", "content": content}
        self.messages.append(message)
        self.trim_history()
        return message
    
    def add_assistant_message(self, content: str, tool_calls: Optional[list] = None) -> dict:
        """Add an assistant message to the conversation."""
        message = {"role": "assistant", "content": content}
        if tool_calls:
            message["tool_calls"] = tool_calls
        self.messages.append(message)
        self.trim_history()
        return message
    
    def add_tool_result(self, tool_call_id: str, tool_name: str, result: str) -> dict:
        """Add a tool execution result to the conversation."""
        # Truncate content if it's too long (e.g. big web pages)
        truncated_result = self.smart_truncate(result)
        
        message = {
            "role": "tool",
            "tool_call_id": tool_call_id,
            "tool_name": tool_name,
            "content": truncated_result
        }
        self.messages.append(message)
        self.trim_history()
        return message

    def smart_truncate(self, content: str) -> str:
        """Smart truncation keeping beginning and end."""
        if len(content) <= self.MAX_CONTENT_LENGTH:
            return content
        
        half = self.MAX_CONTENT_LENGTH // 2
        return (
            f"{content[:half]}\n\n"
            "... [MIDDLE CONTENT TRUNCATED FOR BREVITY] ...\n\n"
            f"{content[-half:]}"
        )

    def trim_history(self):
        """Trim history to stay within MAX_MESSAGES, keeping the system prompt."""
        if len(self.messages) > self.MAX_MESSAGES:
            # Keep system prompt (index 0) and the most recent messages
            system_prompt = self.messages[0]
            recent_messages = self.messages[-(self.MAX_MESSAGES - 1):]
            self.messages = [system_prompt] + recent_messages
    
    def get_messages(self) -> list[dict]:
        """Get all messages in the conversation."""
        return self.messages.copy()
    
    def get_token_estimate(self) -> int:
        """Rough estimate: ~4 characters per token."""
        total_chars = sum(len(str(msg.get("content", ""))) for msg in self.messages)
        return total_chars // 4
    
    def save_to_file(self, filepath: Optional[Path] = None) -> Path:
        """Save conversation history to a JSON file."""
        if filepath is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = config.PROJECT_ROOT / "conversations" / f"conv_{timestamp}.json"
        
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "messages": self.messages
            }, f, ensure_ascii=False, indent=2)
        
        return filepath
    
    def load_from_file(self, filepath: Path) -> bool:
        """Load conversation history from a JSON file."""
        if not filepath.exists():
            return False
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.messages = data.get("messages", [])
        
        return True


# Create global conversation manager instance
conversation = ConversationManager()
