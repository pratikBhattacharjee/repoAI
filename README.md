<div align="center">

# 🤖 RepoAI

### *Conversational Code Intelligence for Your Local Repositories*

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**A personal hobby project by [Pratik Bhattacharjee](https://github.com/pratikbhattacharjee)**

</div>

---

## 📖 Overview

RepoAI is an intelligent CLI tool that brings conversational AI to your codebase. Using state-of-the-art embeddings and Retrieval-Augmented Generation (RAG), it allows you to ask natural language questions about your code and receive contextually accurate answers.

### Why RepoAI?

- **🎯 Semantic Understanding**: Goes beyond keyword matching to understand code context and intent
- **⚡ Fast & Efficient**: Incremental indexing ensures you only process what's changed
- **🔒 Privacy-First**: Everything runs locally; your code never leaves your machine (except embeddings via OpenAI API)
- **🎨 Zero Dependencies**: No vector databases or complex infrastructure required
- **🌍 Universal**: Works with any programming language or text-based codebase

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🧠 **Intelligent Search** | Semantic embeddings understand code meaning, not just syntax |
| 🔄 **Incremental Indexing** | Smart diff detection saves time and API costs |
| 🎯 **Smart Filtering** | Automatically excludes build artifacts, dependencies, and binaries |
| 💻 **Cross-Platform** | Native support for Windows, macOS, and Linux |
| 📦 **Local Storage** | Simple JSONL format—no databases needed |
| 🎓 **Context-Aware** | Retrieves and cites relevant code snippets in answers |

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+** - Modern Python with enhanced type hints
- **OpenAI API Key** - For embeddings and chat completions ([Get one here](https://platform.openai.com/api-keys))

### Installation

```bash
# Clone the repository
git clone https://github.com/pratikbhattacharjee/repoai.git
cd repoai

# Install dependencies
pip install -r requirements.txt

# Install RepoAI as a command-line tool
pip install -e .
```

### Configuration

Create your environment configuration:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```env
OPENAI_API_KEY=sk-your-actual-key-here
```

> **Note**: Keep your API key secure and never commit it to version control.

## 💡 Usage Guide

### 1️⃣ Index Your Repository

Before asking questions, create a semantic index of your codebase:

```bash
# Index the current directory
repoai index .

# Or specify a path
repoai index /path/to/your/project
```

**What happens during indexing?**

1. 🔍 Scans your repository for code and text files
2. ✂️ Splits files into overlapping chunks (maintains context)
3. 🧮 Generates embeddings using OpenAI's `text-embedding-3-small`
4. 💾 Stores everything locally in `.repoai/` directory

**Example output:**

```plaintext
Indexing repository: /home/pratik/my-awesome-app
Found 42 files to consider

Incremental update:
  - New or modified files: 3
  - Deleted files: 1
  - Unchanged files: 38

Processing 3 files...
Indexing files: 100%|████████████████| 3/3 [00:05<00:00, 1.67s/file]

Created 47 new chunks
Saving index...

✓ Index saved successfully!
Total chunks: 523
Total files: 42
```

> **💡 Pro Tip**: Run `repoai index .` again after code changes for incremental updates. Only modified files will be re-processed!

### 2️⃣ Ask Questions

Query your indexed codebase in natural language:

```bash
# Ask about the current directory
repoai ask . "How does user authentication work?"

# Or specify a path
repoai ask /path/to/project "What's the database schema for users?"
```

**Example interaction:**

```plaintext
Loading index...
Loaded 523 chunks from index
Embedding query...
Retrieving relevant chunks...
Generating answer...

================================================================================
ANSWER
================================================================================
The authentication system uses JWT (JSON Web Tokens) for stateless authentication:

**Login Flow** (auth/login.py):
• Users submit credentials via POST to /api/login
• Credentials are validated against the PostgreSQL database
• On success, a JWT token is generated with user_id and expiration

**Token Generation** (auth/jwt.py):
• create_token() generates JWTs signed with SECRET_KEY from config
• Tokens include user_id, issued_at, and expire after 24 hours
• Refresh tokens supported for extended sessions

**Protected Routes** (middleware/auth.py):
• @require_auth decorator validates incoming JWT tokens
• Extracts token from Authorization: Bearer <token> header
• Verifies signature, checks expiration, and decodes user info
• Populates request.user context for downstream handlers

The system also includes password hashing with bcrypt (auth/password.py).

================================================================================
SOURCES
================================================================================
  - auth/login.py (relevance: 0.892)
  - auth/jwt.py (relevance: 0.876)
  - middleware/auth.py (relevance: 0.854)
  - auth/password.py (relevance: 0.789)
  - config.py (relevance: 0.723)
```

## 🏗️ Architecture

RepoAI follows a clean, modular architecture:

```
┌──────────────────────────────────────────────────────────────┐
│                        RepoAI CLI                            │
│                     (Command Handler)                         │
└────────────┬─────────────────────────┬──────────────────────┘
             │                         │
    ┌────────▼─────────┐     ┌─────────▼────────┐
    │  INDEX Command   │     │   ASK Command    │
    └────────┬─────────┘     └─────────┬────────┘
             │                         │
    ┌────────▼─────────┐     ┌─────────▼────────┐
    │  • File Scanner  │     │ • Index Loader   │
    │  • Chunker       │     │ • Retrieval      │
    │  • Embeddings    │     │ • QA Engine      │
    └────────┬─────────┘     └─────────┬────────┘
             │                         │
             └────────┬────────────────┘
                      │
         ┌────────────▼─────────────┐
         │   .repoai/               │
         │   ├── index.jsonl        │
         │   └── meta.json          │
         └──────────────────────────┘
```

### Core Components

| Component | Purpose | Key Technology |
|-----------|---------|----------------|
| **File Scanner** (`fs.py`) | Discovers indexable files with smart filtering | Python pathlib |
| **Chunker** (`chunking.py`) | Splits files into overlapping segments | Custom algorithm |
| **Embeddings** (`embeddings.py`) | Generates semantic vectors | OpenAI API |
| **Index Store** (`index_store.py`) | Persists chunks and metadata | JSONL format |
| **Retrieval** (`retrieval.py`) | Finds relevant chunks | Cosine similarity |
| **QA Engine** (`qa.py`) | Generates contextual answers | GPT-4 API |

## ⚙️ Configuration

RepoAI ships with sensible defaults, but you can customize behavior in `repoai/config.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `CHUNK_SIZE` | 2000 | Characters per text chunk |
| `CHUNK_OVERLAP` | 250 | Overlap between chunks (preserves context) |
| `EMBED_MODEL` | `text-embedding-3-small` | OpenAI embedding model |
| `CHAT_MODEL` | `gpt-4o-mini` | OpenAI chat model for answers |
| `TOP_K` | 6 | Number of relevant chunks to retrieve |
| `MAX_CONTEXT_CHARS` | 12000 | Maximum context size for LLM |
| `MAX_FILE_SIZE` | 1 MB | Files larger than this are skipped |
| `EMBEDDING_BATCH_SIZE` | 100 | Chunks per API request |

## 📁 Supported File Types

### ✅ Indexed Files

RepoAI intelligently indexes these file types:

**Programming Languages**
- Python, JavaScript, TypeScript, Java, Go, Rust
- C, C++, C#, PHP, Ruby, Kotlin, Swift, SQL

**Configuration & Data**
- YAML, TOML, JSON, INI, ENV

**Documentation & Markup**
- Markdown, Plain text, HTML, CSS, SCSS

**Scripts & Shell**
- Bash, Zsh, Shell scripts

**Special Files**
- Dockerfile, Makefile, and other extension-less config files

### ⛔ Excluded

**Directories**
- `.git`, `node_modules`, `dist`, `build`, `.venv`, `__pycache__`
- `.next`, `.nuxt`, `coverage`, `target`, `bin`, `obj`

**File Types**
- Images (PNG, JPG, GIF, SVG, etc.)
- Documents (PDF, DOC, XLS, PPT)
- Media (MP3, MP4, AVI, MOV)
- Archives (ZIP, TAR, GZ, RAR)
- Executables & Libraries (EXE, DLL, SO, JAR)
- Lock files and build artifacts

**Size & Content**
- Files larger than 1 MB
- Empty files (0 bytes)
- Binary files detected during UTF-8 decode attempt

## 💾 Index Storage

RepoAI stores all data locally in the `.repoai/` directory within your repository.

### File Structure

```
your-project/
└── .repoai/
    ├── index.jsonl    # Chunk embeddings (one per line)
    └── meta.json      # Metadata and file hashes
```

### `index.jsonl` Format

Each line represents a single code chunk:

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "rel_path": "src/auth/login.py",
  "chunk_index": 0,
  "content": "def authenticate_user(username, password):\n    ...",
  "embedding": [0.123, -0.456, 0.789, ...],  // 1536 dimensions
  "file_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
}
```

### `meta.json` Format

Tracks indexing metadata:

```json
{
  "file_hashes": {
    "src/auth/login.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "src/auth/jwt.py": "d4735e3a265e16eee03f59718b9b5d03019c07d8b6c51f90da3a666eec13ab35"
  },
  "embed_model": "text-embedding-3-small",
  "chat_model": "gpt-4o-mini",
  "updated_at": "2026-02-24T15:30:45.123456",
  "num_chunks": 523
}
```

### How Incremental Indexing Works

1. **Hash Computation** - SHA256 hash calculated for each file
2. **Comparison** - Hashes compared against `meta.json`
3. **Smart Updates** - Only changed files are re-processed
4. **Cleanup** - Deleted files automatically removed from index
5. **Efficiency** - Saves time and API costs on large codebases

> **Example**: In a 10,000-file codebase, if you modify 5 files, only those 5 are re-embedded!

## 🔧 Troubleshooting

### Common Issues

<details>
<summary><b>❌ "OPENAI_API_KEY not found in environment"</b></summary>

**Solution 1**: Create a `.env` file
```bash
cp .env.example .env
# Edit .env and add: OPENAI_API_KEY=sk-your-actual-key
```

**Solution 2**: Set environment variable
```bash
# Linux/macOS
export OPENAI_API_KEY=sk-your-actual-key

# Windows (PowerShell)
$env:OPENAI_API_KEY="sk-your-actual-key"
```
</details>

<details>
<summary><b>❌ "No index found"</b></summary>

You need to index the repository first:
```bash
repoai index .
```
</details>

<details>
<summary><b>❌ "No indexable files found"</b></summary>

**Possible causes:**
- You're in an empty directory
- All files are in ignored directories (`.git`, `node_modules`, etc.)
- Files are binary or over 1MB

**Solution**: Verify you're in the right directory with code files.
</details>

<details>
<summary><b>⏱️ Indexing is taking too long</b></summary>

**For large repositories:**

1. Index specific subdirectories:
   ```bash
   repoai index ./src  # Only index src folder
   ```

2. Adjust batch size in `repoai/config.py`:
   ```python
   EMBEDDING_BATCH_SIZE = 50  # Reduce from default 100
   ```

3. Use incremental indexing—it's much faster after the first run!
</details>

<details>
<summary><b>🚫 OpenAI API rate limits</b></summary>

**Solutions:**
1. Reduce `EMBEDDING_BATCH_SIZE` in `config.py`
2. Wait 60 seconds and retry
3. Upgrade your OpenAI plan for higher limits
4. Consider using a different embedding model with higher rate limits
</details>

<details>
<summary><b>🐛 ModuleNotFoundError or import errors</b></summary>

Ensure you've installed the package properly:
```bash
pip install -e .
```

Or install dependencies directly:
```bash
pip install -r requirements.txt
```
</details>

## 🧪 Development

### Project Structure

```
repoai/
├── repoai/              # Main package
│   ├── __init__.py      # Package initialization
│   ├── cli.py           # Command-line interface (367 lines)
│   ├── config.py        # Configuration constants (95 lines)
│   ├── fs.py            # File system utilities (136 lines)
│   ├── chunking.py      # Text chunking algorithm (65 lines)
│   ├── embeddings.py    # OpenAI embeddings wrapper (97 lines)
│   ├── index_store.py   # JSONL storage & metadata (285 lines)
│   ├── retrieval.py     # Cosine similarity search (90 lines)
│   ├── qa.py            # Question-answering engine (128 lines)
│   └── utils.py         # Helper utilities (58 lines)
├── tests/               # Test suite
│   ├── __init__.py
│   ├── test_chunking.py      # Chunking algorithm tests
│   └── test_ignore_rules.py  # File filtering tests
├── .env.example         # Environment template
├── .gitignore           # Git ignore rules
├── pyproject.toml       # Package configuration
├── README.md            # This file
└── requirements.txt     # Python dependencies
```

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=repoai

# Run specific test file
pytest tests/test_chunking.py -v

# Run with verbose output
pytest tests/ -vv
```

### Code Quality

```bash
# Format code with Black
black repoai/ tests/

# Type checking with mypy
mypy repoai/

# Linting with flake8
flake8 repoai/ tests/
```

### Contributing Guidelines

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for new functionality
4. Ensure all tests pass (`pytest tests/`)
5. Commit with clear messages (`git commit -m 'Add amazing feature'`)
6. Push to your fork (`git push origin feature/amazing-feature`)
7. Open a Pull Request

> **Note**: This is a personal hobby project, so contributions are welcome but reviewed at the maintainer's discretion.

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Credits

Built with:

- [OpenAI API](https://platform.openai.com/) - Embeddings and chat completion
- [tqdm](https://github.com/tqdm/tqdm) - Progress bars
- [python-dotenv](https://github.com/theskumar/python-dotenv) - Environment variable management
