"""Command-line interface for RepoAI."""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict

from dotenv import load_dotenv
from tqdm import tqdm

from repoai.chunking import chunk_text
from repoai.config import CHAT_MODEL, CHUNK_OVERLAP, CHUNK_SIZE, EMBED_MODEL
from repoai.embeddings import EmbeddingClient
from repoai.fs import discover_files
from repoai.index_store import (
    IndexChunk,
    IndexMetadata,
    create_chunks_for_file,
    filter_chunks_by_deleted_files,
    get_changed_files,
    index_exists,
    load_index,
    save_index,
)
from repoai.qa import answer_question, build_context
from repoai.retrieval import retrieve_top_k
from repoai.utils import compute_file_hash, safe_read_text


def cmd_index(args: argparse.Namespace) -> int:
    """
    Execute the index command.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        Exit code (0 for success, 1 for error)
    """
    repo_path = Path(args.path).resolve()
    
    # Validate path
    if not repo_path.exists():
        print(f"Error: Path does not exist: {repo_path}", file=sys.stderr)
        return 1
    
    if not repo_path.is_dir():
        print(f"Error: Path is not a directory: {repo_path}", file=sys.stderr)
        return 1
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY not found in environment", file=sys.stderr)
        print("Please set it in your .env file or environment variables", file=sys.stderr)
        return 1
    
    print(f"Indexing repository: {repo_path}")
    print()
    
    # Discover files
    print("Discovering files...")
    try:
        discovered_files = discover_files(repo_path)
    except Exception as e:
        print(f"Error discovering files: {e}", file=sys.stderr)
        return 1
    
    if not discovered_files:
        print("No indexable files found in repository")
        return 0
    
    print(f"Found {len(discovered_files)} files to consider")
    
    # Compute hashes for all discovered files
    file_hashes: Dict[Path, str] = {}
    for rel_path in discovered_files:
        full_path = repo_path / rel_path
        try:
            file_hashes[rel_path] = compute_file_hash(full_path)
        except Exception as e:
            print(f"Warning: Could not hash {rel_path}: {e}", file=sys.stderr)
    
    # Load existing index if it exists
    existing_chunks, existing_meta = load_index(repo_path)
    
    # Determine which files need to be indexed
    files_to_index, all_files, deleted_files = get_changed_files(
        discovered_files, file_hashes, existing_meta
    )
    
    if existing_meta:
        print(f"\nIncremental update:")
        print(f"  - New or modified files: {len(files_to_index)}")
        print(f"  - Deleted files: {len(deleted_files)}")
        print(f"  - Unchanged files: {len(all_files) - len(files_to_index)}")
    else:
        print(f"\nInitial indexing of {len(files_to_index)} files")
    
    if not files_to_index and not deleted_files:
        print("\nIndex is up to date, nothing to do")
        return 0
    
    # Filter out chunks from deleted files
    if deleted_files:
        existing_chunks = filter_chunks_by_deleted_files(existing_chunks, deleted_files)
        print(f"Removed chunks from {len(deleted_files)} deleted files")
    
    # Process files that need indexing
    if files_to_index:
        print(f"\nProcessing {len(files_to_index)} files...")
        
        # Initialize embedding client
        try:
            embed_client = EmbeddingClient(model=EMBED_MODEL)
        except Exception as e:
            print(f"Error initializing embedding client: {e}", file=sys.stderr)
            return 1
        
        # Remove old chunks for files we're re-indexing
        files_to_index_strs = {str(f) for f in files_to_index}
        existing_chunks = [
            chunk for chunk in existing_chunks
            if chunk.rel_path not in files_to_index_strs
        ]
        
        new_chunks: list[IndexChunk] = []
        total_chunks_created = 0
        
        # Process each file with progress bar
        for rel_path in tqdm(files_to_index, desc="Indexing files", unit="file"):
            full_path = repo_path / rel_path
            
            # Read file content
            content = safe_read_text(full_path)
            if content is None:
                print(f"\nWarning: Could not read {rel_path}", file=sys.stderr)
                continue
            
            # Skip empty files
            if not content.strip():
                continue
            
            # Chunk the content
            chunks = chunk_text(content, CHUNK_SIZE, CHUNK_OVERLAP)
            if not chunks:
                continue
            
            # Generate embeddings for chunks
            try:
                embeddings = embed_client.embed_texts(chunks)
            except Exception as e:
                print(f"\nError embedding {rel_path}: {e}", file=sys.stderr)
                continue
            
            # Create index chunks
            file_hash = file_hashes[rel_path]
            file_chunks = create_chunks_for_file(
                rel_path, content, file_hash, chunks, embeddings
            )
            
            new_chunks.extend(file_chunks)
            total_chunks_created += len(file_chunks)
        
        print(f"\nCreated {total_chunks_created} new chunks")
        
        # Combine existing and new chunks
        all_chunks = existing_chunks + new_chunks
    else:
        all_chunks = existing_chunks
    
    # Create metadata
    file_hashes_str = {str(k): v for k, v in file_hashes.items()}
    metadata = IndexMetadata(
        file_hashes=file_hashes_str,
        embed_model=EMBED_MODEL,
        chat_model=CHAT_MODEL,
        updated_at=datetime.now().isoformat(),
        num_chunks=len(all_chunks),
    )
    
    # Save index
    print("Saving index...")
    try:
        save_index(repo_path, all_chunks, metadata)
    except Exception as e:
        print(f"Error saving index: {e}", file=sys.stderr)
        return 1
    
    print(f"\nIndex saved successfully!")
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Total files: {len(file_hashes)}")
    
    return 0


def cmd_ask(args: argparse.Namespace) -> int:
    """
    Execute the ask command.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        Exit code (0 for success, 1 for error)
    """
    repo_path = Path(args.path).resolve()
    question = args.question
    
    # Validate path
    if not repo_path.exists():
        print(f"Error: Path does not exist: {repo_path}", file=sys.stderr)
        return 1
    
    if not repo_path.is_dir():
        print(f"Error: Path is not a directory: {repo_path}", file=sys.stderr)
        return 1
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY not found in environment", file=sys.stderr)
        print("Please set it in your .env file or environment variables", file=sys.stderr)
        return 1
    
    # Check if index exists
    if not index_exists(repo_path):
        print(f"Error: No index found for {repo_path}", file=sys.stderr)
        print(f"Please run 'repoai index {repo_path}' first", file=sys.stderr)
        return 1
    
    # Load index
    print("Loading index...")
    try:
        chunks, metadata = load_index(repo_path)
    except Exception as e:
        print(f"Error loading index: {e}", file=sys.stderr)
        return 1
    
    if not chunks:
        print("Error: Index is empty", file=sys.stderr)
        return 1
    
    print(f"Loaded {len(chunks)} chunks from index")
    
    # Initialize embedding client
    try:
        embed_client = EmbeddingClient(model=metadata.embed_model if metadata else EMBED_MODEL)
    except Exception as e:
        print(f"Error initializing embedding client: {e}", file=sys.stderr)
        return 1
    
    # Generate query embedding
    print("Embedding query...")
    try:
        query_embedding = embed_client.embed_text(question)
    except Exception as e:
        print(f"Error embedding query: {e}", file=sys.stderr)
        return 1
    
    # Retrieve relevant chunks
    print("Retrieving relevant chunks...")
    try:
        top_chunks = retrieve_top_k(query_embedding, chunks)
    except Exception as e:
        print(f"Error retrieving chunks: {e}", file=sys.stderr)
        return 1
    
    # Build context
    context = build_context(top_chunks)
    
    # Generate answer
    print("Generating answer...\n")
    try:
        answer = answer_question(
            question,
            context,
            model=metadata.chat_model if metadata else CHAT_MODEL,
        )
    except Exception as e:
        print(f"Error generating answer: {e}", file=sys.stderr)
        return 1
    
    # Display results
    print("=" * 80)
    print("ANSWER")
    print("=" * 80)
    print(answer)
    print()
    print("=" * 80)
    print("SOURCES")
    print("=" * 80)
    
    # Group chunks by file
    files_seen = set()
    for chunk, score in top_chunks:
        if chunk.rel_path not in files_seen:
            print(f"  - {chunk.rel_path} (relevance: {score:.3f})")
            files_seen.add(chunk.rel_path)
    
    print()
    
    return 0


def main() -> int:
    """Main entry point for the CLI."""
    # Load environment variables from .env file
    load_dotenv()
    
    # Create argument parser
    parser = argparse.ArgumentParser(
        description="RepoAI - Ask questions about your codebase using embeddings and RAG",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Index command
    index_parser = subparsers.add_parser(
        "index",
        help="Index a repository for searching",
    )
    index_parser.add_argument(
        "path",
        help="Path to the repository to index",
    )
    
    # Ask command
    ask_parser = subparsers.add_parser(
        "ask",
        help="Ask a question about an indexed repository",
    )
    ask_parser.add_argument(
        "path",
        help="Path to the indexed repository",
    )
    ask_parser.add_argument(
        "question",
        help="Question to ask about the codebase",
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Execute command
    if args.command == "index":
        return cmd_index(args)
    elif args.command == "ask":
        return cmd_ask(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
