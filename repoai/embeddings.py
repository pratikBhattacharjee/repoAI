"""OpenAI embeddings API wrapper with batching support."""

import os
from typing import List

from openai import OpenAI

from repoai.config import EMBED_MODEL, EMBEDDING_BATCH_SIZE


class EmbeddingClient:
    """
    Client for generating embeddings using OpenAI's API.
    
    This class wraps the OpenAI API and provides batching functionality
    to efficiently process large numbers of texts.
    """
    
    def __init__(self, api_key: str | None = None, model: str = EMBED_MODEL):
        """
        Initialize the embedding client.
        
        Args:
            api_key: OpenAI API key. If None, will use OPENAI_API_KEY env var.
            model: Name of the embedding model to use
            
        Raises:
            ValueError: If no API key is provided and OPENAI_API_KEY is not set
        """
        if api_key is None:
            api_key = os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            raise ValueError(
                "OpenAI API key must be provided or set in OPENAI_API_KEY environment variable"
            )
        
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as a list of floats
        """
        response = self.client.embeddings.create(
            model=self.model,
            input=text,
        )
        return response.data[0].embedding
    
    def embed_texts(
        self,
        texts: List[str],
        batch_size: int = EMBEDDING_BATCH_SIZE,
    ) -> List[List[float]]:
        """
        Generate embeddings for multiple texts with batching.
        
        This method processes texts in batches to optimize API usage
        and handle rate limits more gracefully.
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts to process in each API call
            
        Returns:
            List of embedding vectors, one per input text
            
        Raises:
            ValueError: If texts list is empty
        """
        if not texts:
            raise ValueError("texts list cannot be empty")
        
        embeddings: List[List[float]] = []
        
        # Process in batches
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            response = self.client.embeddings.create(
                model=self.model,
                input=batch,
            )
            
            # Extract embeddings in order
            batch_embeddings = [item.embedding for item in response.data]
            embeddings.extend(batch_embeddings)
        
        return embeddings
