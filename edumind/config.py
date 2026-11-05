"""All EduMind settings live here. No other file hardcodes paths, model names, or limits."""

import os
from pathlib import Path

from dotenv import load_dotenv

from edumind.errors import EduMindError

load_dotenv()

APP_NAME = "EduMind AI"


# --- Folders (read the environment on every call so tests can point them elsewhere) ---

def data_dir() -> Path:
    """Folder for the database, uploads and indexes. Env EDUMIND_DATA_DIR, default 'data'."""
    return Path(os.getenv("EDUMIND_DATA_DIR", "data"))


def db_path() -> Path:
    """Path of the SQLite database file."""
    return data_dir() / "edumind.db"


def upload_dir() -> Path:
    """Folder where uploaded PDFs are stored."""
    return data_dir() / "uploads"


def index_dir() -> Path:
    """Folder where FAISS indexes are stored."""
    return data_dir() / "indexes"


def sample_db_path() -> Path:
    """Demo database committed to git for viewing. Built by scripts/make_sample_db.py."""
    return Path("sample_data") / "edumind_sample.db"


def ensure_dirs() -> None:
    """Create the data, uploads and indexes folders if they don't exist."""
    for folder in (data_dir(), upload_dir(), index_dir()):
        folder.mkdir(parents=True, exist_ok=True)


# --- Embeddings and retrieval ---

EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
EMBEDDING_DIM = 384
CHUNK_SIZE = 800  # characters
CHUNK_OVERLAP = 150  # characters
TOP_K = 5
MIN_SCORE = 0.30

# --- Upload limits ---

MAX_FILE_MB = 50
MAX_PAGES = 500
PDF_VIEW_ZOOM = 2  # how sharply the PDF viewer draws a page


# --- Claude ---

def llm_model() -> str:
    """Claude model name. Env EDUMIND_MODEL, default 'claude-sonnet-5-5'."""
    return os.getenv("EDUMIND_MODEL", "claude-sonnet-5-5")


LLM_MAX_TOKENS = 1500
# How hard Claude thinks before answering: "low" | "medium" | "high". Thinking uses output
# tokens, so a low effort keeps answers fast, cheap and inside LLM_MAX_TOKENS.
LLM_EFFORT = "low"
SUMMARY_DIRECT_LIMIT_CHARS = 120_000
QUIZ_SIZES = (5, 10, 15)
QUIZ_MAX_CHUNKS = 30
QUIZ_TOKENS_PER_QUESTION = 250
SUMMARY_MAX_TOKENS = 3000

# Fill in USD per million tokens from Anthropic's pricing page.
MODEL_PRICES_PER_MTOK = {
    "claude-sonnet-5-5": {"input": None, "output": None},
    "claude-opus-5-5": {"input": None, "output": None},
}


def demo_mode() -> bool:
    """Presentation mock: chat, summary and quiz are pre-written. Env EDUMIND_DEMO_MODE=1 turns it on."""
    return os.getenv("EDUMIND_DEMO_MODE") == "1"


def get_api_key() -> str:
    """Return the Claude API key from the environment, or raise a friendly error if missing."""
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key or key == "your-key-here":
        raise EduMindError(
            "The Claude API key is missing. Add ANTHROPIC_API_KEY to your .env file.", "config"
        )
    return key


# --- Form limits ---

NOTEBOOK_NAME_MAX = 60
FIRST_NAME_MAX = 50
PASSWORD_MIN_LENGTH = 8
