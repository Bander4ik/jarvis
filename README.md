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
