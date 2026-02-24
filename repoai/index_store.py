"""Index storage and retrieval using JSONL format."""

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from repoai.config import INDEX_DIR_NAME, INDEX_FILE_NAME, META_FILE_NAME


class IndexChunk:
    """Represents a single chunk in the index."""
    
    def __init__(
        self,
        id: str,
        rel_path: str,
        chunk_index: int,
        content: str,
        embedding: List[float],
        file_hash: str,
    ):
        self.id = id
        self.rel_path = rel_path
        self.chunk_index = chunk_index
        self.content = content
        self.embedding = embedding
        self.file_hash = file_hash
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert chunk to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "rel_path": self.rel_path,
            "chunk_index": self.chunk_index,
            "content": self.content,
            "embedding": self.embedding,
            "file_hash": self.file_hash,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "IndexChunk":
        """Create chunk from dictionary."""
        return cls(
            id=data["id"],
            rel_path=data["rel_path"],
            chunk_index=data["chunk_index"],
            content=data["content"],
            embedding=data["embedding"],
            file_hash=data["file_hash"],
        )


class IndexMetadata:
    """Metadata about the index."""
    
    def __init__(
        self,
        file_hashes: Dict[str, str],
        embed_model: str,
        chat_model: str,
        updated_at: str,
        num_chunks: int,
    ):
        self.file_hashes = file_hashes
        self.embed_model = embed_model
        self.chat_model = chat_model
        self.updated_at = updated_at
        self.num_chunks = num_chunks
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metadata to dictionary for JSON serialization."""
        return {
            "file_hashes": self.file_hashes,
            "embed_model": self.embed_model,
            "chat_model": self.chat_model,
            "updated_at": self.updated_at,
            "num_chunks": self.num_chunks,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "IndexMetadata":
        """Create metadata from dictionary."""
        return cls(
            file_hashes=data.get("file_hashes", {}),
            embed_model=data.get("embed_model", ""),
            chat_model=data.get("chat_model", ""),
            updated_at=data.get("updated_at", ""),
            num_chunks=data.get("num_chunks", 0),
        )


def get_index_dir(repo_path: Path) -> Path:
    """Get the path to the index directory."""
    return repo_path / INDEX_DIR_NAME


def get_index_file_path(repo_path: Path) -> Path:
    """Get the path to the index JSONL file."""
    return get_index_dir(repo_path) / INDEX_FILE_NAME


def get_meta_file_path(repo_path: Path) -> Path:
    """Get the path to the metadata JSON file."""
    return get_index_dir(repo_path) / META_FILE_NAME


def load_index(repo_path: Path) -> tuple[List[IndexChunk], Optional[IndexMetadata]]:
    """
    Load index and metadata from disk.
    
    Args:
        repo_path: Path to the repository
        
    Returns:
        Tuple of (list of chunks, metadata or None if doesn't exist)
    """
    index_file = get_index_file_path(repo_path)
    meta_file = get_meta_file_path(repo_path)
    
    chunks: List[IndexChunk] = []
    metadata: Optional[IndexMetadata] = None
    
    # Load chunks from JSONL
    if index_file.exists():
        with open(index_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    data = json.loads(line)
                    chunks.append(IndexChunk.from_dict(data))
    
    # Load metadata
    if meta_file.exists():
        with open(meta_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            metadata = IndexMetadata.from_dict(data)
    
    return chunks, metadata


def save_index(
    repo_path: Path,
    chunks: List[IndexChunk],
    metadata: IndexMetadata,
) -> None:
    """
    Save index and metadata to disk.
    
    Args:
        repo_path: Path to the repository
        chunks: List of chunks to save
        metadata: Metadata to save
    """
    from repoai.utils import ensure_dir
    
    index_dir = get_index_dir(repo_path)
    ensure_dir(index_dir)
    
    index_file = get_index_file_path(repo_path)
    meta_file = get_meta_file_path(repo_path)
    
    # Write chunks as JSONL
    with open(index_file, "w", encoding="utf-8") as f:
        for chunk in chunks:
            json.dump(chunk.to_dict(), f)
            f.write("\n")
    
    # Write metadata as JSON
    with open(meta_file, "w", encoding="utf-8") as f:
        json.dump(metadata.to_dict(), f, indent=2)


def create_chunks_for_file(
    rel_path: Path,
    content: str,
    file_hash: str,
    chunk_texts: List[str],
    embeddings: List[List[float]],
) -> List[IndexChunk]:
    """
    Create IndexChunk objects for a file.
    
    Args:
        rel_path: Relative path to the file
        content: Full file content (unused but kept for potential future use)
        file_hash: Hash of the file content
        chunk_texts: List of chunk texts
        embeddings: List of embeddings for each chunk
        
    Returns:
        List of IndexChunk objects
    """
    chunks: List[IndexChunk] = []
    
    for i, (chunk_text, embedding) in enumerate(zip(chunk_texts, embeddings)):
        chunk = IndexChunk(
            id=str(uuid.uuid4()),
            rel_path=str(rel_path),
            chunk_index=i,
            content=chunk_text,
            embedding=embedding,
            file_hash=file_hash,
        )
        chunks.append(chunk)
    
    return chunks


def get_changed_files(
    discovered_files: List[Path],
    file_hashes: Dict[Path, str],
    metadata: Optional[IndexMetadata],
) -> tuple[List[Path], List[Path], Set[str]]:
    """
    Determine which files have changed, are new, or were deleted.
    
    Args:
        discovered_files: List of files discovered in the repo
        file_hashes: Dict mapping file paths to their current hashes
        metadata: Previous index metadata, or None if no index exists
        
    Returns:
        Tuple of (files to index, all discovered files, deleted file paths)
    """
    if metadata is None:
        # No previous index, all files are new
        return discovered_files, discovered_files, set()
    
    old_hashes = metadata.file_hashes
    files_to_index: List[Path] = []
    
    # Check which files are new or changed
    for file_path in discovered_files:
        file_path_str = str(file_path)
        current_hash = file_hashes.get(file_path, "")
        old_hash = old_hashes.get(file_path_str, "")
        
        if current_hash != old_hash:
            files_to_index.append(file_path)
    
    # Find deleted files (in old index but not in current discovery)
    current_file_set = {str(f) for f in discovered_files}
    deleted_files = set(old_hashes.keys()) - current_file_set
    
    return files_to_index, discovered_files, deleted_files


def filter_chunks_by_deleted_files(
    chunks: List[IndexChunk],
    deleted_files: Set[str],
) -> List[IndexChunk]:
    """
    Remove chunks for files that no longer exist.
    
    Args:
        chunks: List of all chunks
        deleted_files: Set of file paths that were deleted
        
    Returns:
        List of chunks with deleted file chunks removed
    """
    return [chunk for chunk in chunks if chunk.rel_path not in deleted_files]


def index_exists(repo_path: Path) -> bool:
    """
    Check if an index exists for the given repository.
    
    Args:
        repo_path: Path to the repository
        
    Returns:
        True if index exists, False otherwise
    """
    index_file = get_index_file_path(repo_path)
    meta_file = get_meta_file_path(repo_path)
    return index_file.exists() and meta_file.exists()
