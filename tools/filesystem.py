"""
Jarvis AI Agent - File System Tools
====================================
Tools for file and directory operations.
"""

import os
import shutil
from pathlib import Path
from typing import Optional
from datetime import datetime
from config import config


def get_tool_definitions() -> list[dict]:
    """Get tool definitions for the LLM."""
    return [
        {
            "type": "function",
            "function": {
                "name": "read_file",
                "description": "Read the contents of a file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "The path to the file to read"
                        }
                    },
                    "required": ["path"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "write_file",
                "description": "Write content to a file (creates or overwrites)",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "The path to the file to write"
                        },
                        "content": {
                            "type": "string",
                            "description": "The content to write to the file"
                        }
                    },
                    "required": ["path", "content"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "list_directory",
                "description": "List files and folders in a directory",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "The directory path to list"
                        }
                    },
                    "required": ["path"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "create_directory",
                "description": "Create a new directory",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "The path of the directory to create"
                        }
                    },
                    "required": ["path"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "move_file",
                "description": "Move or rename a file or directory",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "source": {
                            "type": "string",
                            "description": "The source path"
                        },
                        "destination": {
                            "type": "string",
                            "description": "The destination path"
                        }
                    },
                    "required": ["source", "destination"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "delete_file",
                "description": "Delete a file or empty directory",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "The path to delete"
                        }
                    },
                    "required": ["path"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "get_file_info",
                "description": "Get information about a file (size, dates, etc.)",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "The path to the file"
                        }
                    },
                    "required": ["path"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "search_files",
                "description": "Search for files matching a pattern",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "directory": {
                            "type": "string",
                            "description": "The directory to search in"
                        },
                        "pattern": {
                            "type": "string",
                            "description": "The glob pattern to match (e.g., '*.txt', '**/*.py')"
                        }
                    },
                    "required": ["directory", "pattern"]
                }
            }
        }
    ]



def is_safe_path(path: str) -> bool:
    """Check if path is safe to access."""
    try:
        path_obj = Path(path).resolve()
        path_str = str(path_obj)
        
        # Check against dangerous paths
        for dangerous in config.DANGEROUS_PATHS:
            if path_str.lower().startswith(dangerous.lower()):
                return False
        return True
    except Exception:
        return False


def read_file(path: str) -> str:
    """Read the contents of a file."""
    if not is_safe_path(path):
        return "❌ Error: Access to system files denied for safety"

    try:
        file_path = Path(path)
        if not file_path.exists():
            return f"Error: File not found: {path}"
        if not file_path.is_file():
            return f"Error: Path is not a file: {path}"
        
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        return f"File contents ({len(content)} characters):\n\n{content}"
    except Exception as e:
        return f"Error reading file: {str(e)}"


def write_file(path: str, content: str) -> str:
    """Write content to a file."""
    if not is_safe_path(path):
        return "❌ Error: Access to system files denied for safety"
    try:
        file_path = Path(path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        return f"Successfully wrote {len(content)} characters to {path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"


def list_directory(path: str) -> str:
    """List files and folders in a directory."""
    if not is_safe_path(path):
        return "❌ Error: Access to system files denied for safety"
    try:
        dir_path = Path(path)
        if not dir_path.exists():
            return f"Error: Directory not found: {path}"
        if not dir_path.is_dir():
            return f"Error: Path is not a directory: {path}"
        
        items = list(dir_path.iterdir())
        if not items:
            return f"Directory is empty: {path}"
        
        # Sort: directories first, then files
        dirs = sorted([i for i in items if i.is_dir()])
        files = sorted([i for i in items if i.is_file()])
        
        result = [f"Contents of {path}:\n"]
        
        for d in dirs:
            result.append(f"  📁 {d.name}/")
        for f in files:
            size = f.stat().st_size
            result.append(f"  📄 {f.name} ({_format_size(size)})")
        
        result.append(f"\nTotal: {len(dirs)} folders, {len(files)} files")
        return "\n".join(result)
    except Exception as e:
        return f"Error listing directory: {str(e)}"


def create_directory(path: str) -> str:
    """Create a new directory."""
    if not is_safe_path(path):
        return "❌ Error: Access to system files denied for safety"
    try:
        dir_path = Path(path)
        dir_path.mkdir(parents=True, exist_ok=True)
        return f"Successfully created directory: {path}"
    except Exception as e:
        return f"Error creating directory: {str(e)}"


def move_file(source: str, destination: str) -> str:
    """Move or rename a file or directory."""
    if not is_safe_path(source) or not is_safe_path(destination):
        return "❌ Error: Access to system files denied for safety"
    try:
        source_path = Path(source)
        if not source_path.exists():
            return f"Error: Source not found: {source}"
        
        dest_path = Path(destination)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        
        shutil.move(str(source_path), str(dest_path))
        return f"Successfully moved {source} to {destination}"
    except Exception as e:
        return f"Error moving file: {str(e)}"


def delete_file(path: str) -> str:
    """Delete a file or empty directory."""
    if not is_safe_path(path):
        return "❌ Error: Access to system files denied for safety"
    try:
        file_path = Path(path)
        if not file_path.exists():
            return f"Error: Path not found: {path}"
        
        if file_path.is_file():
            file_path.unlink()
            return f"Successfully deleted file: {path}"
        elif file_path.is_dir():
            file_path.rmdir()  # Only works for empty directories
            return f"Successfully deleted directory: {path}"
    except Exception as e:
        return f"Error deleting: {str(e)}"


def get_file_info(path: str) -> str:
    """Get information about a file."""
    if not is_safe_path(path):
        return "❌ Error: Access to system files denied for safety"
    try:
        file_path = Path(path)
        if not file_path.exists():
            return f"Error: Path not found: {path}"
        
        stat = file_path.stat()
        info = [
            f"File information for: {path}",
            f"  Type: {'Directory' if file_path.is_dir() else 'File'}",
            f"  Size: {_format_size(stat.st_size)}",
            f"  Created: {datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')}",
            f"  Modified: {datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}",
            f"  Accessed: {datetime.fromtimestamp(stat.st_atime).strftime('%Y-%m-%d %H:%M:%S')}",
        ]
        return "\n".join(info)
    except Exception as e:
        return f"Error getting file info: {str(e)}"


def search_files(directory: str, pattern: str) -> str:
    """Search for files matching a pattern."""
    if not is_safe_path(directory):
        return "❌ Error: Access to system files denied for safety"
    try:
        dir_path = Path(directory)
        if not dir_path.exists():
            return f"Error: Directory not found: {directory}"
        
        matches = list(dir_path.glob(pattern))
        
        if not matches:
            return f"No files found matching '{pattern}' in {directory}"
        
        result = [f"Found {len(matches)} matches for '{pattern}' in {directory}:\n"]
        for match in matches[:50]:  # Limit to 50 results
            rel_path = match.relative_to(dir_path)
            if match.is_file():
                result.append(f"  📄 {rel_path}")
            else:
                result.append(f"  📁 {rel_path}/")
        
        if len(matches) > 50:
            result.append(f"\n  ... and {len(matches) - 50} more")
        
        return "\n".join(result)
    except Exception as e:
        return f"Error searching files: {str(e)}"


def _format_size(size: int) -> str:
    """Format file size in human-readable format."""
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


# Tool executor mapping
TOOL_EXECUTORS = {
    "read_file": read_file,
    "write_file": write_file,
    "list_directory": list_directory,
    "create_directory": create_directory,
    "move_file": move_file,
    "delete_file": delete_file,
    "get_file_info": get_file_info,
    "search_files": search_files,
}


def execute_tool(name: str, **kwargs) -> str:
    """Execute a file system tool by name."""
    if name not in TOOL_EXECUTORS:
        return f"Error: Unknown tool: {name}"
    return TOOL_EXECUTORS[name](**kwargs)
