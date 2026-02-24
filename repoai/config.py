"""Configuration constants and defaults for RepoAI."""

from typing import Final

# Chunking settings
CHUNK_SIZE: Final[int] = 2000
CHUNK_OVERLAP: Final[int] = 250

# Model settings
EMBED_MODEL: Final[str] = "text-embedding-3-small"
CHAT_MODEL: Final[str] = "gpt-4o-mini"

# Retrieval settings
TOP_K: Final[int] = 6
MAX_CONTEXT_CHARS: Final[int] = 12000

# File processing settings
MAX_FILE_SIZE: Final[int] = 1_048_576  # 1MB in bytes
EMBEDDING_BATCH_SIZE: Final[int] = 100

# Index storage
INDEX_DIR_NAME: Final[str] = ".repoai"
INDEX_FILE_NAME: Final[str] = "index.jsonl"
META_FILE_NAME: Final[str] = "meta.json"

# Included file extensions (text/code files)
INCLUDED_EXTENSIONS: Final[tuple[str, ...]] = (
    # Programming languages
    ".py", ".js", ".ts", ".tsx", ".jsx",
    ".java", ".go", ".rs", ".cpp", ".c", ".cs",
    ".php", ".rb", ".kt", ".swift", ".sql",
    # Markup and data
    ".md", ".txt", ".yml", ".yaml", ".toml", ".json", ".ini", ".env",
    # Scripts and config
    ".sh", ".bash", ".zsh",
    # Web
    ".html", ".css", ".scss",
)

# Binary extensions to explicitly exclude
BINARY_EXTENSIONS: Final[tuple[str, ...]] = (
    # Images
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg", ".webp",
    # Documents
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    # Audio/Video
    ".mp3", ".mp4", ".wav", ".avi", ".mov", ".flv", ".wmv",
    # Archives
    ".zip", ".tar", ".gz", ".bz2", ".rar", ".7z",
    # Executables and libraries
    ".exe", ".dll", ".so", ".dylib", ".a", ".o",
    # Fonts
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    # Lock files
    ".lock",
    # Other binary formats
    ".pyc", ".pyo", ".pyd", ".class", ".jar",
)

# Directories to ignore
IGNORED_DIRECTORIES: Final[tuple[str, ...]] = (
    ".git",
    ".svn",
    ".hg",
    "node_modules",
    "dist",
    "build",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".next",
    ".nuxt",
    "coverage",
    ".pytest_cache",
    ".tox",
    ".egg-info",
    "target",  # Rust
    "out",
    "bin",
    "obj",  # C#
    ".idea",
    ".vscode",
    ".repoai",  # Our own index directory
)
