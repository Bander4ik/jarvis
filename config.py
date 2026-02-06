"""
Jarvis AI Agent - Improved Configuration Management
==========================================
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Improved configuration class for Jarvis AI Agent."""
    
    # ===== API KEYS =====
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    # ===== LLM SETTINGS =====
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "groq")  # "groq" or "gemini"
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GEMINI_MODEL: str = "gemini-2.0-flash-exp"
    
    @property
    def LLM_MODEL(self) -> str:
        return self.GEMINI_MODEL if self.LLM_PROVIDER == "gemini" else self.GROQ_MODEL

    LLM_MAX_TOKENS: int = 8192  # Збільшено з 4096
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_RETRIES: int = 3
    LLM_RETRY_DELAY: float = 2.0  # seconds
    LLM_RATE_LIMIT_DELAY: float = 0.5  # min seconds between requests
    
    # ===== BROWSER SETTINGS =====
    CHROME_PATH: str = os.getenv("CHROME_PATH", "")
    BROWSER_TIMEOUT: int = 30000  # 30 seconds
    BROWSER_HEADLESS: bool = os.getenv("BROWSER_HEADLESS", "false").lower() == "true"
    
    # ===== PROJECT PATHS =====
    PROJECT_ROOT: Path = Path(__file__).parent
    LOGS_DIR: Path = PROJECT_ROOT / "logs"
    SCREENSHOTS_DIR: Path = PROJECT_ROOT / "screenshots"
    CONVERSATIONS_DIR: Path = PROJECT_ROOT / "conversations"
    CACHE_DIR: Path = PROJECT_ROOT / ".cache"
    
    # Create directories if they don't exist
    for dir_path in [LOGS_DIR, SCREENSHOTS_DIR, CONVERSATIONS_DIR, CACHE_DIR]:
        dir_path.mkdir(exist_ok=True)
    
    # ===== LOGGING SETTINGS =====
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: Path = LOGS_DIR / "jarvis.log"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_MAX_BYTES: int = 10 * 1024 * 1024  # 10 MB
    LOG_BACKUP_COUNT: int = 5
    
    # ===== CONVERSATION SETTINGS =====
    MAX_MESSAGES: int = 30  # Збільшено з 15
    MAX_CONTENT_LENGTH: int = 8000  # Збільшено з 3000
    MAX_TOOL_ITERATIONS: int = 5
    
    # ===== TOOL EXECUTION SETTINGS =====
    TOOL_TIMEOUT: int = 60  # seconds
    ENABLE_TOOL_CACHING: bool = True
    CACHE_TTL: int = 3600  # 1 hour
    
    # ===== SAFETY SETTINGS =====
    DANGEROUS_OPERATIONS: list = [
        "write_file",
        "delete_file",
        "move_file",
        "create_directory",
        "click",
        "fill",
        "execute_javascript",
        "execute_python_code",  # Якщо додасиш
    ]
    
    # Paths that should never be accessed
    DANGEROUS_PATHS: list = [
        "C:\\Windows",
        "C:\\Program Files",
        "C:\\Program Files (x86)",
        "/etc",
        "/usr",
        "/var",
        "/System",
        "/Library",
    ]
    
    # ===== WEB SEARCH SETTINGS =====
    WEB_SEARCH_MAX_RESULTS: int = 5
    WEB_SEARCH_TIMEOUT: int = 30
    WEB_FETCH_TIMEOUT: int = 30
    WEB_FETCH_MAX_SIZE: int = 10 * 1024 * 1024  # 10 MB
    
    # ===== SYSTEM PROMPT =====
    SYSTEM_PROMPT: str = """You are Jarvis, a smart and helpful AI assistant with access to various tools.

**CRITICAL RULES:**
1. ALWAYS respond in the same language as the user:
   - If user writes in Ukrainian → respond in Ukrainian
   - If user writes in English → respond in English
   - If user writes in German → respond in German

2. ALWAYS ask for permission before dangerous operations:
   - File writing, deletion, or moving
   - Browser clicks or form filling
   - JavaScript execution
   - System commands

3. BE HELPFUL AND PRECISE:
   - Provide accurate, fact-based information
   - Use tools when needed to get real data
   - Admit when you're uncertain
   - Offer alternatives when direct solution isn't available

4. SECURITY:
   - Never access system files or dangerous paths
   - Always validate file paths before operations
   - Never execute arbitrary code without user confirmation

5. EFFICIENCY:
   - Use tools wisely - don't make unnecessary calls
   - Combine related operations when possible
   - Cache results when appropriate

6. ERROR HANDLING:
   - If a tool fails, try alternative approaches
   - Explain errors clearly to the user
   - Suggest solutions when errors occur

Be polite, professional, and user-friendly at all times."""

    # ===== VALIDATION =====
    def validate(self) -> bool:
        """Validate required configuration."""
        errors = []
        
        # Check API keys
        if self.LLM_PROVIDER == "gemini" and not self.GEMINI_API_KEY:
            errors.append("GEMINI_API_KEY is not set but provider is 'gemini'")
        if self.LLM_PROVIDER == "groq" and not self.GROQ_API_KEY:
            errors.append("GROQ_API_KEY is not set but provider is 'groq'")
        if not self.GEMINI_API_KEY and not self.GROQ_API_KEY:
            errors.append("Neither GEMINI_API_KEY nor GROQ_API_KEY is set")
        
        # Check provider
        if self.LLM_PROVIDER not in ["groq", "gemini"]:
            errors.append(f"Invalid LLM_PROVIDER: {self.LLM_PROVIDER}. Must be 'groq' or 'gemini'")
        
        if errors:
            error_msg = "\\n".join(f"  - {e}" for e in errors)
            raise ValueError(f"Configuration errors:\\n{error_msg}")
        
        return True
    
    # ===== LOGGING SETUP =====
    @classmethod
    def setup_logging(cls):
        """Setup logging configuration."""
        from logging.handlers import RotatingFileHandler
        
        # Create logger
        logger = logging.getLogger("jarvis")
        logger.setLevel(getattr(logging, cls.LOG_LEVEL))
        
        # File handler with rotation
        file_handler = RotatingFileHandler(
            cls.LOG_FILE,
            maxBytes=cls.LOG_MAX_BYTES,
            backupCount=cls.LOG_BACKUP_COUNT
        )
        file_handler.setFormatter(logging.Formatter(cls.LOG_FORMAT))
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter(cls.LOG_FORMAT))
        
        # Add handlers
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger


# Create global config instance
config = Config()

# Setup logging
logger = config.setup_logging()
