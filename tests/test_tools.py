"""
Jarvis AI Agent - Tool Tests
============================
Test suite for filesystem, browser, and web search tools.
"""

import pytest
from pathlib import Path
import tempfile
import shutil


# ===== FILESYSTEM TOOLS TESTS =====

def test_read_write_file():
    """Test reading and writing files."""
    from tools.filesystem import write_file, read_file
    
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = Path(tmpdir) / "test.txt"
        content = "Hello, Jarvis! This is a test."
        
        # Write file
        result = write_file(str(test_file), content)
        assert "Successfully" in result
        
        # Read file
        result = read_file(str(test_file))
        assert content in result


def test_list_directory():
    """Test listing directory contents."""
    from tools.filesystem import list_directory, write_file
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test files
        for i in range(3):
            write_file(f"{tmpdir}/file{i}.txt", f"Content {i}")
        
        # List directory
        result = list_directory(tmpdir)
        assert "file0.txt" in result
        assert "file1.txt" in result
        assert "file2.txt" in result


def test_create_directory():
    """Test creating directories."""
    from tools.filesystem import create_directory, list_directory
    
    with tempfile.TemporaryDirectory() as tmpdir:
        new_dir = Path(tmpdir) / "new_folder"
        
        # Create directory
        result = create_directory(str(new_dir))
        assert "Successfully" in result
        assert new_dir.exists()


def test_delete_file():
    """Test deleting files."""
    from tools.filesystem import write_file, delete_file
    
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = Path(tmpdir) / "to_delete.txt"
        
        # Create file
        write_file(str(test_file), "Delete me")
        assert test_file.exists()
        
        # Delete file
        result = delete_file(str(test_file))
        assert "Successfully" in result
        assert not test_file.exists()


def test_move_file():
    """Test moving/renaming files."""
    from tools.filesystem import write_file, move_file
    
    with tempfile.TemporaryDirectory() as tmpdir:
        source = Path(tmpdir) / "source.txt"
        dest = Path(tmpdir) / "destination.txt"
        
        # Create source file
        write_file(str(source), "Move me")
        assert source.exists()
        
        # Move file
        result = move_file(str(source), str(dest))
        assert "Successfully" in result
        assert not source.exists()
        assert dest.exists()


def test_search_files():
    """Test searching for files with pattern."""
    from tools.filesystem import write_file, search_files
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test files
        write_file(f"{tmpdir}/test1.txt", "Content")
        write_file(f"{tmpdir}/test2.txt", "Content")
        write_file(f"{tmpdir}/other.log", "Content")
        
        # Search for .txt files
        result = search_files(tmpdir, "*.txt")
        assert "test1.txt" in result
        assert "test2.txt" in result
        assert "other.log" not in result


def test_get_file_info():
    """Test getting file information."""
    from tools.filesystem import write_file, get_file_info
    
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = Path(tmpdir) / "info_test.txt"
        
        # Create file
        write_file(str(test_file), "Some content for info")
        
        # Get info
        result = get_file_info(str(test_file))
        assert "Type: File" in result
        assert "Size:" in result
        assert "Created:" in result


# ===== WEB SEARCH TOOLS TESTS =====

def test_web_search_basic():
    """Test basic web search."""
    from tools.web_search import web_search
    
    result = web_search("Python programming", max_results=3)
    assert "Python" in result or "python" in result.lower()
    assert "http" in result.lower()


def test_news_search():
    """Test news search."""
    from tools.web_search import news_search
    
    result = news_search("technology", max_results=3)
    assert len(result) > 0


@pytest.mark.skip(reason="Requires network access")
def test_fetch_url():
    """Test fetching URL content."""
    from tools.web_search import fetch_url
    
    result = fetch_url("https://example.com")
    assert "Example Domain" in result or "example" in result.lower()


# ===== AGENT TESTS =====

def test_agent_initialization():
    """Test agent initialization."""
    from agent.core import JarvisAgent
    
    agent = JarvisAgent()
    assert agent.llm is not None
    assert agent.conversation is not None
    assert len(agent.tools) > 0


def test_conversation_management():
    """Test conversation history management."""
    from agent.conversation import ConversationManager
    
    conv = ConversationManager()
    
    # Should start with system prompt
    assert len(conv.messages) == 1
    assert conv.messages[0]["role"] == "system"
    
    # Add user message
    conv.add_user_message("Hello, Jarvis!")
    assert len(conv.messages) == 2
    
    # Add assistant message
    conv.add_assistant_message("Hello! How can I help you?")
    assert len(conv.messages) == 3
    
    # Reset
    conv.reset()
    assert len(conv.messages) == 1


def test_conversation_trimming():
    """Test conversation history trimming."""
    from agent.conversation import ConversationManager
    
    conv = ConversationManager()
    original_max = conv.MAX_MESSAGES
    conv.MAX_MESSAGES = 5  # Set low for testing
    
    # Add many messages
    for i in range(10):
        conv.add_user_message(f"Message {i}")
        conv.add_assistant_message(f"Response {i}")
    
    # Should be trimmed to MAX_MESSAGES
    assert len(conv.messages) <= conv.MAX_MESSAGES
    
    # Restore original
    conv.MAX_MESSAGES = original_max


def test_conversation_save_load():
    """Test saving and loading conversation."""
    from agent.conversation import ConversationManager
    
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = Path(tmpdir) / "test_conv.json"
        
        # Create conversation
        conv = ConversationManager()
        conv.add_user_message("Test message")
        conv.add_assistant_message("Test response")
        
        # Save
        saved_path = conv.save_to_file(filepath)
        assert saved_path.exists()
        
        # Load in new conversation
        new_conv = ConversationManager()
        success = new_conv.load_from_file(filepath)
        assert success
        assert len(new_conv.messages) == len(conv.messages)


# ===== CONFIRMATION TESTS =====

def test_dangerous_operation_detection():
    """Test detection of dangerous operations."""
    from agent.confirmation import ConfirmationManager
    
    cm = ConfirmationManager()
    
    assert cm.is_dangerous("write_file") == True
    assert cm.is_dangerous("delete_file") == True
    assert cm.is_dangerous("read_file") == False
    assert cm.is_dangerous("list_directory") == False


def test_operation_description():
    """Test generation of operation descriptions."""
    from agent.confirmation import ConfirmationManager
    
    cm = ConfirmationManager()
    
    desc = cm.get_operation_description("write_file", {"path": "/test/file.txt"})
    assert "файл" in desc.lower()
    assert "/test/file.txt" in desc


# ===== INTEGRATION TESTS =====

@pytest.mark.integration
def test_full_agent_workflow():
    """Test complete agent workflow with file operations."""
    from agent.core import JarvisAgent
    
    with tempfile.TemporaryDirectory() as tmpdir:
        agent = JarvisAgent()
        
        # Test file creation through agent
        response = agent.process_message(
            f"Create a file at {tmpdir}/test.txt with content 'Integration test'"
        )
        
        # Verify file was created
        test_file = Path(tmpdir) / "test.txt"
        assert test_file.exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
