"""Utility functions for file operations and hashing."""

import hashlib
from pathlib import Path
from typing import Optional


def compute_file_hash(path: Path) -> str:
    """
    Compute SHA256 hash of file content.
    
    Args:
        path: Path to the file to hash
        
    Returns:
        Hexadecimal string representation of the SHA256 hash
        
    Raises:
        IOError: If file cannot be read
    """
    sha256_hash = hashlib.sha256()
    
    with open(path, "rb") as f:
        # Read file in chunks to handle large files efficiently
        for chunk in iter(lambda: f.read(8192), b""):
            sha256_hash.update(chunk)
    
    return sha256_hash.hexdigest()


def safe_read_text(path: Path) -> Optional[str]:
    """
    Safely read file as UTF-8 text.
    
    Args:
        path: Path to the file to read
        
    Returns:
        File contents as string, or None if file cannot be decoded as UTF-8
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except (UnicodeDecodeError, IOError):
        return None


def ensure_dir(path: Path) -> None:
    """
    Ensure directory exists, creating it if necessary.
    
    Args:
        path: Path to the directory to ensure exists
    """
    path.mkdir(parents=True, exist_ok=True)
