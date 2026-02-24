"""Text chunking utilities for splitting documents into overlapping chunks."""

from typing import List

from repoai.config import CHUNK_OVERLAP, CHUNK_SIZE


def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> List[str]:
    """
    Split text into overlapping chunks.
    
    This function splits the input text into chunks of approximately chunk_size
    characters, with overlap characters of overlap between consecutive chunks.
    This overlap helps maintain context across chunk boundaries.
    
    Args:
        text: The text to chunk
        chunk_size: Target size for each chunk in characters
        overlap: Number of characters to overlap between chunks
        
    Returns:
        List of text chunks. Returns empty list for empty text.
        
    Raises:
        ValueError: If chunk_size <= overlap or if either is negative
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    
    if overlap < 0:
        raise ValueError("overlap cannot be negative")
    
    if overlap >= chunk_size:
        raise ValueError("overlap must be less than chunk_size")
    
    # Handle empty or very short text
    if not text:
        return []
    
    if len(text) <= chunk_size:
        return [text]
    
    chunks: List[str] = []
    start = 0
    
    while start < len(text):
        # Calculate end position for this chunk
        end = start + chunk_size
        
        # Extract the chunk
        chunk = text[start:end]
        chunks.append(chunk)
        
        # Move start position forward by (chunk_size - overlap)
        # This creates the overlap between chunks
        start += chunk_size - overlap
        
        # If we're at or past the end, we're done
        if end >= len(text):
            break
    
    return chunks
