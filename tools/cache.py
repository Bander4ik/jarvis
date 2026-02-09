"""
Jarvis AI Agent - Caching System
===============================
Provides caching decorator using diskcache.
"""

from functools import wraps
from diskcache import Cache
import hashlib
from config import config

# Initialize cache in project's cache directory
cache = Cache(directory=str(config.CACHE_DIR))

def cached(ttl=3600):
    """Cache decorator for tool results."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not config.ENABLE_TOOL_CACHING:
                return func(*args, **kwargs)
                
            # Create cache key from function name and args
            # Sort kwargs to ensure consistent key
            sorted_kwargs = dict(sorted(kwargs.items()))
            key_data = f"{func.__name__}:{str(args)}:{str(sorted_kwargs)}"
            cache_key = hashlib.md5(key_data.encode()).hexdigest()
            
            # Try to get from cache
            result = cache.get(cache_key)
            if result is not None:
                return result
            
            # Execute and cache
            result = func(*args, **kwargs)
            cache.set(cache_key, result, expire=ttl or config.CACHE_TTL)
            return result
        return wrapper
    return decorator
