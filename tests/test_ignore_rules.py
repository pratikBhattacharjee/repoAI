"""Tests for file system ignore rules and text file detection."""

from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from repoai.fs import is_text_file, should_ignore


def test_should_ignore_git_directory():
    """Test that .git directories are ignored."""
    root = Path("/repo")
    path = Path("/repo/.git/config")
    
    assert should_ignore(path, root) is True


def test_should_ignore_node_modules():
    """Test that node_modules directories are ignored."""
    root = Path("/repo")
    path = Path("/repo/node_modules/package/index.js")
    
    assert should_ignore(path, root) is True


def test_should_ignore_pycache():
    """Test that __pycache__ directories are ignored."""
    root = Path("/repo")
    path = Path("/repo/src/__pycache__/module.pyc")
    
    assert should_ignore(path, root) is True


def test_should_ignore_venv():
    """Test that virtual environment directories are ignored."""
    root = Path("/repo")
    
    assert should_ignore(Path("/repo/.venv/lib/python"), root) is True
    assert should_ignore(Path("/repo/venv/lib/python"), root) is True
    assert should_ignore(Path("/repo/env/lib/python"), root) is True


def test_should_ignore_build_dirs():
    """Test that build directories are ignored."""
    root = Path("/repo")
    
    assert should_ignore(Path("/repo/dist/main.js"), root) is True
    assert should_ignore(Path("/repo/build/output.o"), root) is True
    assert should_ignore(Path("/repo/.next/cache"), root) is True


def test_should_ignore_repoai_index():
    """Test that our own index directory is ignored."""
    root = Path("/repo")
    path = Path("/repo/.repoai/index.jsonl")
    
    assert should_ignore(path, root) is True


def test_should_not_ignore_source_files():
    """Test that normal source files are not ignored."""
    root = Path("/repo")
    
    assert should_ignore(Path("/repo/src/main.py"), root) is False
    assert should_ignore(Path("/repo/src/utils.js"), root) is False
    assert should_ignore(Path("/repo/README.md"), root) is False


def test_should_not_ignore_nested_source():
    """Test that nested source files are not ignored."""
    root = Path("/repo")
    path = Path("/repo/src/components/Button.tsx")
    
    assert should_ignore(path, root) is False


def test_is_text_file_with_temp_files():
    """Test is_text_file with actual temporary files."""
    with TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        
        # Create a text file
        text_file = tmppath / "test.py"
        text_file.write_text("print('hello')", encoding="utf-8")
        assert is_text_file(text_file) is True
        
        # Create an empty file
        empty_file = tmppath / "empty.txt"
        empty_file.write_text("", encoding="utf-8")
        assert is_text_file(empty_file) is False
        
        # Create a large file (over 1MB)
        large_file = tmppath / "large.txt"
        large_file.write_text("a" * 2_000_000, encoding="utf-8")
        assert is_text_file(large_file) is False
        
        # Create a binary file
        binary_file = tmppath / "test.png"
        binary_file.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
        assert is_text_file(binary_file) is False


def test_is_text_file_nonexistent():
    """Test is_text_file with nonexistent file."""
    assert is_text_file(Path("/nonexistent/file.py")) is False


def test_is_text_file_directory():
    """Test is_text_file with directory."""
    with TemporaryDirectory() as tmpdir:
        assert is_text_file(Path(tmpdir)) is False


def test_is_text_file_known_extensions():
    """Test that files with known text extensions are candidates."""
    with TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        
        # Test various text file extensions
        extensions = [".py", ".js", ".ts", ".md", ".txt", ".yml", ".json"]
        
        for ext in extensions:
            test_file = tmppath / f"test{ext}"
            test_file.write_text("content", encoding="utf-8")
            assert is_text_file(test_file) is True, f"Failed for {ext}"


def test_is_text_file_binary_extensions():
    """Test that files with binary extensions are rejected."""
    with TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        
        # Test various binary file extensions
        extensions = [".png", ".jpg", ".pdf", ".mp4", ".zip", ".exe"]
        
        for ext in extensions:
            test_file = tmppath / f"test{ext}"
            test_file.write_bytes(b"binary content")
            assert is_text_file(test_file) is False, f"Failed for {ext}"


def test_is_text_file_no_extension():
    """Test files without extensions."""
    with TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)
        
        # Files like Dockerfile, Makefile should be detected as text
        dockerfile = tmppath / "Dockerfile"
        dockerfile.write_text("FROM python:3.11", encoding="utf-8")
        assert is_text_file(dockerfile) is True
        
        makefile = tmppath / "Makefile"
        makefile.write_text("all:\n\techo 'test'", encoding="utf-8")
        assert is_text_file(makefile) is True
