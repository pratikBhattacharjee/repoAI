"""Tests for the chunking module."""

import pytest

from repoai.chunking import chunk_text


def test_chunk_text_basic():
    """Test basic chunking functionality."""
    text = "a" * 1000
    chunks = chunk_text(text, chunk_size=100, overlap=10)
    
    # Should create multiple chunks
    assert len(chunks) > 1
    
    # Each chunk should be approximately chunk_size
    for chunk in chunks[:-1]:  # All but last
        assert len(chunk) == 100
    
    # Last chunk might be shorter
    assert len(chunks[-1]) <= 100


def test_chunk_text_overlap():
    """Test that overlap works correctly."""
    text = "abcdefghijklmnopqrstuvwxyz" * 10  # 260 chars
    chunks = chunk_text(text, chunk_size=100, overlap=20)
    
    # There should be overlap between consecutive chunks
    for i in range(len(chunks) - 1):
        # The last 20 chars of chunk i should match the first 20 of chunk i+1
        overlap_from_first = chunks[i][-20:]
        overlap_from_second = chunks[i + 1][:20]
        assert overlap_from_first == overlap_from_second


def test_chunk_text_empty():
    """Test chunking empty text."""
    chunks = chunk_text("", chunk_size=100, overlap=10)
    assert chunks == []


def test_chunk_text_shorter_than_chunk_size():
    """Test text shorter than chunk size."""
    text = "short"
    chunks = chunk_text(text, chunk_size=100, overlap=10)
    
    assert len(chunks) == 1
    assert chunks[0] == text


def test_chunk_text_exact_chunk_size():
    """Test text exactly equal to chunk size."""
    text = "a" * 100
    chunks = chunk_text(text, chunk_size=100, overlap=10)
    
    assert len(chunks) == 1
    assert chunks[0] == text


def test_chunk_text_invalid_params():
    """Test invalid parameter handling."""
    text = "test"
    
    # chunk_size must be positive
    with pytest.raises(ValueError):
        chunk_text(text, chunk_size=0, overlap=10)
    
    with pytest.raises(ValueError):
        chunk_text(text, chunk_size=-1, overlap=10)
    
    # overlap cannot be negative
    with pytest.raises(ValueError):
        chunk_text(text, chunk_size=100, overlap=-1)
    
    # overlap must be less than chunk_size
    with pytest.raises(ValueError):
        chunk_text(text, chunk_size=100, overlap=100)
    
    with pytest.raises(ValueError):
        chunk_text(text, chunk_size=100, overlap=150)


def test_chunk_text_no_overlap():
    """Test chunking with zero overlap."""
    text = "a" * 300
    chunks = chunk_text(text, chunk_size=100, overlap=0)
    
    assert len(chunks) == 3
    assert all(len(chunk) == 100 for chunk in chunks)


def test_chunk_text_large_overlap():
    """Test chunking with large overlap."""
    text = "a" * 200
    chunks = chunk_text(text, chunk_size=100, overlap=90)
    
    # With high overlap, we get many chunks
    assert len(chunks) > 10
    
    # Each chunk (except last) should be 100 chars
    for chunk in chunks[:-1]:
        assert len(chunk) == 100


def test_chunk_text_preserves_content():
    """Test that chunking preserves all content."""
    text = "The quick brown fox jumps over the lazy dog" * 50
    chunks = chunk_text(text, chunk_size=100, overlap=20)
    
    # Reconstruct text by taking non-overlapping parts
    reconstructed = chunks[0]
    for i in range(1, len(chunks)):
        reconstructed += chunks[i][20:]  # Skip the overlap
    
    assert reconstructed == text
