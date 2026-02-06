"""
Jarvis AI Agent - Configuration Management
==========================================
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Configuration class for Jarvis AI Agent."""
    
    # API Keys
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    # LLM Settings
    # Choose between "groq" or "gemini"
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "groq")
    
    # Default models for each provider
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GEMINI_MODEL: str = "gemini-flash-latest"
    
    # Active model based on provider
    @property
    def LLM_MODEL(self) -> str:
        if self.LLM_PROVIDER == "gemini":
            return self.GEMINI_MODEL
        return self.GROQ_MODEL

    LLM_MAX_TOKENS: int = 4096
    LLM_TEMPERATURE: float = 0.7
    
    # Chrome Settings
    CHROME_PATH: str = os.getenv("CHROME_PATH", "")
    
    # Project Paths
    PROJECT_ROOT: Path = Path(__file__).parent
    
    # Dangerous operations that require confirmation
    DANGEROUS_OPERATIONS: list = [
        "write_file",
        "delete_file", 
        "move_file",
        "create_directory",
        "click",
        "fill",
        "execute_javascript",
        "keypress",
    ]
    
    # System prompt for the agent
    SYSTEM_PROMPT: str = """You are Jarvis, a smart AI assistant.
IMPORTANT: 
1. Always ask for permission before dangerous operations (file writing, deletion, browser clicks).
2. If the user speaks Ukrainian, you MUST reply in Ukrainian.
3. Be helpful, precise, and polite."""

    def validate(self) -> bool:
        """Validate required configuration."""
        if self.LLM_PROVIDER == "gemini" and not self.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not set in .env file, but provider is gemini")
        if self.LLM_PROVIDER == "groq" and not self.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is not set in .env file, but provider is groq")
        if not self.GEMINI_API_KEY and not self.GROQ_API_KEY:
            raise ValueError("Neither GEMINI_API_KEY nor GROQ_API_KEY is set in .env file")
        return True


# Create global config instance
config = Config()
