"""File system utilities for discovering and filtering files."""

from pathlib import Path
from typing import List

from repoai.config import (
    BINARY_EXTENSIONS,
    IGNORED_DIRECTORIES,
    INCLUDED_EXTENSIONS,
    MAX_FILE_SIZE,
)
from repoai.utils import safe_read_text


def should_ignore(path: Path, root: Path) -> bool:
    """
    Check if a path should be ignored based on ignore rules.
    
    Args:
        path: Path to check
        root: Root directory of the repository
        
    Returns:
        True if path should be ignored, False otherwise
    """
    # Get the relative path from root
    try:
        rel_path = path.relative_to(root)
    except ValueError:
        # Path is not relative to root, ignore it
        return True
    
    # Check if any part of the path matches ignored directories
    for part in rel_path.parts:
        if part in IGNORED_DIRECTORIES:
            return True
    
    return False


def is_text_file(path: Path) -> bool:
    """
    Determine if a file is a text file that should be indexed.
    
    This checks:
    1. File extension is in the included list
    2. File extension is not in the binary list
    3. File size is under the limit
    4. File can be decoded as UTF-8 text
    
    Args:
        path: Path to the file to check
        
    Returns:
        True if file should be indexed, False otherwise
    """
    # Check if file exists and is a file
    if not path.is_file():
        return False
    
    # Check file size
    try:
        file_size = path.stat().st_size
        if file_size > MAX_FILE_SIZE:
            return False
        if file_size == 0:
            return False
    except OSError:
        return False
    
    # Get file extension
    ext = path.suffix.lower()
    
    # Explicitly exclude binary extensions
    if ext in BINARY_EXTENSIONS:
        return False
    
    # Include files with known text extensions
    if ext in INCLUDED_EXTENSIONS:
        # Still verify it's actually text by trying to read it
        content = safe_read_text(path)
        return content is not None
    
    # For files without extension or unknown extensions, try to read as text
    # This allows indexing of files like Dockerfile, Makefile, etc.
    if not ext or ext not in BINARY_EXTENSIONS:
        content = safe_read_text(path)
        return content is not None
    
    return False


def discover_files(root_path: Path) -> List[Path]:
    """
    Discover all indexable files in a repository.
    
    This walks the directory tree starting from root_path and returns
    a list of all files that should be indexed, applying ignore rules
    and text file detection.
    
    Args:
        root_path: Root directory to scan
        
    Returns:
        List of Path objects representing files to index (relative to root_path)
        
    Raises:
        ValueError: If root_path doesn't exist or is not a directory
    """
    if not root_path.exists():
        raise ValueError(f"Path does not exist: {root_path}")
    
    if not root_path.is_dir():
        raise ValueError(f"Path is not a directory: {root_path}")
    
    indexable_files: List[Path] = []
    
    # Walk the directory tree
    for item in root_path.rglob("*"):
        # Skip if should be ignored
        if should_ignore(item, root_path):
            continue
        
        # Skip directories (we only care about files)
        if item.is_dir():
            continue
        
        # Check if it's a text file
        if is_text_file(item):
            # Store as relative path
            rel_path = item.relative_to(root_path)
            indexable_files.append(rel_path)
    
    return sorted(indexable_files)
