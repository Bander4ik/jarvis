# 🎯 JARVIS PROJECT - IMMEDIATE ACTION CHECKLIST

## ✅ ЩО ВЖЕ ЗРОБЛЕНО

1. ✅ **Створено `.gitignore`** - API ключі тепер захищені
2. ✅ **Створено `browser_improved.py`** - Виправлено утечку ресурсів, додано cleanup
3. ✅ **Створено `llm_improved.py`** - Додано retry logic, rate limiting, error handling
4. ✅ **Створено `config_improved.py`** - Покращена конфігурація з logging
5. ✅ **Створено `tests/test_tools.py`** - Базові тести для всіх компонентів
6. ✅ **Створено `IMPROVEMENTS.md`** - Повний звіт про покращення

---

## 🔥 ТЕРМІНОВО ЗРОБИТИ (СЬОГОДНІ)

### 1. Замінити старі файли на покращені

```bash
# Backup старих файлів
mv tools/browser.py tools/browser_old.py
mv agent/llm.py agent/llm_old.py
mv config.py config_old.py

# Перейменувати покращені версії
mv tools/browser_improved.py tools/browser.py
mv agent/llm_improved.py agent/llm.py
mv config_improved.py config.py
```

### 2. Оновити dependencies

Відредагуй `requirements.txt`:

```txt
# LLM Integration
groq>=0.11.0
google-genai>=0.8.0

# Browser Automation
playwright>=1.48.0

# Web Search
ddgs>=6.4.2

# Environment Management
python-dotenv>=1.0.0

# Async HTTP Client
httpx[http2]>=0.27.0

# Terminal UI
rich>=13.9.0

# Development / Testing
pytest>=8.3.0
pytest-asyncio>=0.24.0

# NEW: Logging
structlog>=24.0.0
```

Встанови:
```bash
pip install -r requirements.txt --upgrade
```

### 3. Встановити Playwright браузери

```bash
playwright install chromium
```

### 4. Додати timeout для tool execution

У `tools/router.py` додай:

```python
import signal
from contextlib import contextmanager

@contextmanager
def timeout(seconds=60):
    def timeout_handler(signum, frame):
        raise TimeoutError(f"Tool timed out after {seconds}s")
    
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)

def execute_tool(tool_name: str, arguments: dict, ask_confirmation: bool = True) -> str:
    # ... existing code ...
    
    try:
        with timeout(config.TOOL_TIMEOUT):  # 60 seconds
            return module.execute_tool(tool_name, **arguments)
    except TimeoutError as e:
        return f"⏱️ Tool execution timeout: {e}"
    except Exception as e:
        return f"❌ Error executing tool '{tool_name}': {str(e)}"
```

### 5. Видалити `.env` з Git (якщо є)

```bash
git rm --cached .env
git commit -m "Remove .env from git history"
git push
```

---

## ⚡ ЗРОБИТИ ПРОТЯГОМ ТИЖНЯ

### 6. Додати safe path checking у filesystem.py

```python
from config import config

def is_safe_path(path: str) -> bool:
    """Check if path is safe to access."""
    path_obj = Path(path).resolve()
    path_str = str(path_obj)
    
    for dangerous in config.DANGEROUS_PATHS:
        if path_str.startswith(dangerous):
            return False
    return True

# В кожній функції додай:
def write_file(path: str, content: str) -> str:
    if not is_safe_path(path):
        return "❌ Error: Access to system files denied for safety"
    # ... rest of code
```

### 7. Запустити тести

```bash
pytest tests/ -v
```

Якщо є помилки - виправ їх.

### 8. Створити README.md

```markdown
# 🤖 Jarvis AI Agent

AI-асистент з доступом до файлової системи, браузера та веб-пошуку.

## 🚀 Встановлення

1. Clone repo
2. Install dependencies: `pip install -r requirements.txt`
3. Install playwright: `playwright install chromium`
4. Create `.env` file with API keys
5. Run: `python main.py`

## 📝 Налаштування

Створи `.env` файл:
```env
GROQ_API_KEY=your_key_here
GEMINI_API_KEY=your_key_here  # optional
LLM_PROVIDER=groq  # or "gemini"
```

## 🛠️ Доступні Tools

- 📁 File System: read, write, list, delete, move files
- 🌐 Browser: open URLs, click, fill forms, screenshots
- 🔍 Web Search: search web, fetch URLs, news search

## 📖 Використання

```bash
python main.py
```

Commands:
- `/help` - Show help
- `/tools` - List available tools
- `/clear` - Clear conversation
- `/save` - Save conversation
- `/exit` - Exit

## 🧪 Testing

```bash
pytest tests/ -v
```

## 📄 License

MIT
```

### 9. Оновити conversation.py

```python
class ConversationManager:
    MAX_MESSAGES: int = 30  # Було 15
    MAX_CONTENT_LENGTH: int = 8000  # Було 3000
    
    def smart_truncate(self, content: str) -> str:
        """Smart truncation keeping beginning and end."""
        if len(content) <= self.MAX_CONTENT_LENGTH:
            return content
        
        half = self.MAX_CONTENT_LENGTH // 2
        return (
            f"{content[:half]}\\n\\n"
            "... [MIDDLE CONTENT TRUNCATED FOR BREVITY] ...\\n\\n"
            f"{content[-half:]}"
        )
```

### 10. Додати .env.example

Створи файл `.env.example`:

```env
# Jarvis AI Agent Configuration
# Copy this file to .env and fill in your API keys

# Groq API Key (https://console.groq.com)
GROQ_API_KEY=your_groq_api_key_here

# Gemini API Key (https://aistudio.google.com/app/apikey)
GEMINI_API_KEY=your_gemini_api_key_here

# LLM Provider: "groq" or "gemini"
LLM_PROVIDER=groq

# Optional: Chrome path
# CHROME_PATH=C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe

# Optional: Browser headless mode
BROWSER_HEADLESS=false

# Optional: Logging level
LOG_LEVEL=INFO
```

---

## 📊 ЗРОБИТИ ПРОТЯГОМ МІСЯЦЯ

### 11. Додати метрики та статистику

```python
# tools/metrics.py
from dataclasses import dataclass
from typing import Dict, List
import time

@dataclass
class ToolMetric:
    calls: int = 0
    errors: int = 0
    total_time: float = 0.0
    avg_time: float = 0.0

class MetricsCollector:
    def __init__(self):
        self.metrics: Dict[str, ToolMetric] = {}
    
    def record_call(self, tool_name: str, duration: float, success: bool):
        if tool_name not in self.metrics:
            self.metrics[tool_name] = ToolMetric()
        
        m = self.metrics[tool_name]
        m.calls += 1
        m.total_time += duration
        m.avg_time = m.total_time / m.calls
        
        if not success:
            m.errors += 1
    
    def get_stats(self) -> dict:
        return {
            name: {
                "calls": m.calls,
                "errors": m.errors,
                "success_rate": (m.calls - m.errors) / m.calls if m.calls > 0 else 0,
                "avg_time_ms": m.avg_time * 1000
            }
            for name, m in self.metrics.items()
        }
```

### 12. Додати caching

```python
# tools/cache.py
from functools import wraps
from diskcache import Cache
import hashlib
import json

cache = Cache('.cache')

def cached(ttl=3600):
    """Cache decorator for tool results."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create cache key from function name and args
            key_data = f"{func.__name__}:{args}:{kwargs}"
            cache_key = hashlib.md5(key_data.encode()).hexdigest()
            
            # Try to get from cache
            result = cache.get(cache_key)
            if result is not None:
                return result
            
            # Execute and cache
            result = func(*args, **kwargs)
            cache.set(cache_key, result, expire=ttl)
            return result
        return wrapper
    return decorator

# Використання:
@cached(ttl=3600)
def web_search(query: str, max_results: int = 5):
    # ... existing code
```

### 13. Створити GitHub Actions для CI/CD

`.github/workflows/test.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        playwright install chromium
    
    - name: Run tests
      run: pytest tests/ -v
```

---

## 🎓 ДОДАТКОВІ ІНСТРУМЕНТИ (ОПЦІОНАЛЬНО)

### Додай Code Execution Tool

```python
# tools/code_executor.py
import subprocess
import tempfile
from pathlib import Path

def execute_python_code(code: str, timeout: int = 5) -> str:
    """Execute Python code in isolated subprocess."""
    with tempfile.TemporaryDirectory() as tmpdir:
        script_path = Path(tmpdir) / "script.py"
        script_path.write_text(code)
        
        try:
            result = subprocess.run(
                ["python", str(script_path)],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            if result.returncode == 0:
                return f"✓ Output:\\n{result.stdout}"
            else:
                return f"❌ Error:\\n{result.stderr}"
        except subprocess.TimeoutExpired:
            return f"⏱️ Execution timeout ({timeout}s)"
        except Exception as e:
            return f"❌ Error: {e}"
```

---

## 📝 CHECKLIST SUMMARY

### Today (2-3 hours):
- [ ] Замінити старі файли на improved версії
- [ ] Оновити requirements.txt
- [ ] pip install -r requirements.txt --upgrade
- [ ] playwright install chromium
- [ ] Видалити .env з Git
- [ ] Додати timeout у router.py

### This Week (4-6 hours):
- [ ] Додати safe_path checking
- [ ] Запустити тести
- [ ] Створити README.md
- [ ] Оновити MAX_MESSAGES і MAX_CONTENT_LENGTH
- [ ] Створити .env.example

### This Month (8-10 hours):
- [ ] Додати metrics
- [ ] Додати caching
- [ ] Створити GitHub Actions
- [ ] Додати code executor (optional)
- [ ] Написати documentation

---

## 🎯 PRIORITY ORDER

**P0 (Critical - Do NOW):**
1. Замінити browser.py та llm.py на improved версії
2. Додати .gitignore та видалити .env з Git
3. Додати timeout для tools

**P1 (Important - This Week):**
4. Safe path checking
5. Run tests
6. Update MAX_MESSAGES/MAX_CONTENT_LENGTH

**P2 (Nice to Have - This Month):**
7. Metrics and caching
8. Better documentation
9. CI/CD

---

## 🚀 START NOW

```bash
cd C:\\Users\\cupak\\CascadeProjects\\jarvis

# 1. Backup and replace files
git add .
git commit -m "Backup before improvements"

# 2. Replace files
mv tools/browser.py tools/browser_old.py
mv tools/browser_improved.py tools/browser.py

mv agent/llm.py agent/llm_old.py
mv agent/llm_improved.py agent/llm.py

mv config.py config_old.py
mv config_improved.py config.py

# 3. Update dependencies
pip install -r requirements.txt --upgrade
playwright install chromium

# 4. Test
python main.py

# 5. Commit improvements
git add .
git commit -m "Implement improvements: browser cleanup, llm retry logic, improved config"
git push
```

---

**Готовий почати? Давай! 🚀**
