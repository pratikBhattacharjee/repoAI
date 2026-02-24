"""Question answering using retrieved context and LLM."""

import os
from typing import List, Tuple

from openai import OpenAI

from repoai.config import CHAT_MODEL, MAX_CONTEXT_CHARS
from repoai.index_store import IndexChunk


def build_context(
    chunks_with_scores: List[Tuple[IndexChunk, float]],
    max_chars: int = MAX_CONTEXT_CHARS,
) -> str:
    """
    Build a context string from retrieved chunks.
    
    This function formats the retrieved chunks into a context string that
    will be passed to the LLM. It includes file paths and chunk content,
    and respects the maximum character limit.
    
    Args:
        chunks_with_scores: List of (chunk, similarity_score) tuples
        max_chars: Maximum number of characters for the context
        
    Returns:
        Formatted context string
    """
    if not chunks_with_scores:
        return "No relevant code found in the repository."
    
    context_parts: List[str] = []
    current_length = 0
    
    for chunk, score in chunks_with_scores:
        # Format: file path, chunk info, and content
        chunk_text = (
            f"File: {chunk.rel_path} (chunk {chunk.chunk_index}, relevance: {score:.3f})\n"
            f"```\n{chunk.content}\n```\n"
        )
        
        chunk_length = len(chunk_text)
        
        # Check if adding this chunk would exceed the limit
        if current_length + chunk_length > max_chars:
            # If we haven't added any chunks yet, add this one truncated
            if not context_parts:
                remaining = max_chars - current_length - 100
                if remaining > 0:
                    truncated_content = chunk.content[:remaining] + "... [truncated]"
                    chunk_text = (
                        f"File: {chunk.rel_path} (chunk {chunk.chunk_index}, relevance: {score:.3f})\n"
                        f"```\n{truncated_content}\n```\n"
                    )
                    context_parts.append(chunk_text)
            break
        
        context_parts.append(chunk_text)
        current_length += chunk_length
    
    return "\n".join(context_parts)


def answer_question(
    question: str,
    context: str,
    model: str = CHAT_MODEL,
    api_key: str | None = None,
) -> str:
    """
    Answer a question using the provided context and LLM.
    
    Args:
        question: User's question about the codebase
        context: Retrieved context from the codebase
        model: Name of the chat model to use
        api_key: OpenAI API key. If None, uses OPENAI_API_KEY env var.
        
    Returns:
        Answer from the LLM
        
    Raises:
        ValueError: If no API key is provided and OPENAI_API_KEY is not set
    """
    if api_key is None:
        api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        raise ValueError(
            "OpenAI API key must be provided or set in OPENAI_API_KEY environment variable"
        )
    
    client = OpenAI(api_key=api_key)
    
    system_prompt = """You are a code assistant helping developers understand their codebase.

Your task is to answer questions about the code using ONLY the provided context from the repository.

Important guidelines:
1. Base your answer ONLY on the code snippets provided in the context
2. If the context doesn't contain enough information to answer the question, clearly state what's missing
3. Always cite the specific file paths when referencing code
4. Be concise but thorough
5. If you see patterns or connections across multiple files, point them out
6. If the question cannot be answered from the context, say so clearly"""

    user_prompt = f"""Context from the codebase:

{context}

---

Question: {question}

Please answer based on the context above."""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.1,  # Low temperature for more consistent, factual responses
    )
    
    return response.choices[0].message.content or "No response generated."
