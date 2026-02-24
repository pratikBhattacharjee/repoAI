"""Retrieval utilities for finding relevant chunks using cosine similarity."""

import math
from typing import List, Tuple

from repoai.config import TOP_K
from repoai.index_store import IndexChunk


def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """
    Compute cosine similarity between two vectors.
    
    Cosine similarity is calculated as:
        similarity = (A · B) / (||A|| * ||B||)
    
    Where:
        A · B is the dot product of vectors A and B
        ||A|| and ||B|| are the magnitudes (L2 norms) of the vectors
    
    Args:
        vec_a: First vector
        vec_b: Second vector
        
    Returns:
        Cosine similarity score between -1 and 1 (typically 0 to 1 for embeddings)
        
    Raises:
        ValueError: If vectors have different lengths or are empty
    """
    if len(vec_a) != len(vec_b):
        raise ValueError(
            f"Vectors must have same length: {len(vec_a)} != {len(vec_b)}"
        )
    
    if not vec_a:
        raise ValueError("Vectors cannot be empty")
    
    # Calculate dot product
    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    
    # Calculate magnitudes
    magnitude_a = math.sqrt(sum(a * a for a in vec_a))
    magnitude_b = math.sqrt(sum(b * b for b in vec_b))
    
    # Avoid division by zero
    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0
    
    return dot_product / (magnitude_a * magnitude_b)


def retrieve_top_k(
    query_embedding: List[float],
    chunks: List[IndexChunk],
    k: int = TOP_K,
) -> List[Tuple[IndexChunk, float]]:
    """
    Retrieve the top-k most relevant chunks for a query.
    
    This function computes the cosine similarity between the query embedding
    and each chunk's embedding, then returns the k chunks with highest similarity.
    
    Args:
        query_embedding: Embedding vector for the query
        chunks: List of indexed chunks to search
        k: Number of top results to return
        
    Returns:
        List of (chunk, similarity_score) tuples, sorted by descending similarity
        
    Raises:
        ValueError: If chunks list is empty or k is not positive
    """
    if not chunks:
        raise ValueError("chunks list cannot be empty")
    
    if k <= 0:
        raise ValueError("k must be positive")
    
    # Compute similarity for each chunk
    scored_chunks: List[Tuple[IndexChunk, float]] = []
    
    for chunk in chunks:
        similarity = cosine_similarity(query_embedding, chunk.embedding)
        scored_chunks.append((chunk, similarity))
    
    # Sort by similarity (descending) and return top-k
    scored_chunks.sort(key=lambda x: x[1], reverse=True)
    
    return scored_chunks[:k]
