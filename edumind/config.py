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

# Typos: unknown words in a question are matched to the closest word of the course files.
SPELL_MIN_WORD = 3  # shorter words are left alone
SPELL_CUTOFF = 0.8  # how similar (0-1) a course word must be to replace the typed word

# Highlighting in the PDF viewer: only the passage lines that best match what the AI wrote.
HIGHLIGHT_MAX_LINES = 3  # at most this many lines picked by meaning per citation
HIGHLIGHT_MAX_QUOTES = 8  # the AI's own quotes are checked word for word, so a whole list may be marked
HIGHLIGHT_MARGIN = 0.08  # other lines are kept only if they score within this of the best line
HIGHLIGHT_MIN_CHARS = 12  # shorter lines (page numbers, lone words) are never highlighted
HIGHLIGHT_MIN_SCORE = 0.40  # a line must match at least this well; footers and titles score lower
# A line found on this share of a file's pages (and on at least REPEATED_MIN_PAGES pages) is a footer or
# a repeated section title, and is never highlighted.
REPEATED_LINE_SHARE = 0.3
REPEATED_MIN_PAGES = 3
# Chat memory: the AI sees the last few messages of the notebook's chat, so follow-up questions
# ("explain that more simply", "and the second one?") make sense. Older answers are cut to keep requests small.
CHAT_MEMORY_MESSAGES = 6  # 3 questions and their answers
CHAT_MEMORY_ANSWER_CHARS = 1500
# The chat also sees a course outline (the first line of each page) so it can answer broad
# questions like "what will the exam focus on?". These limits keep that outline small.
OUTLINE_LINE_CHARS = 100
OUTLINE_MAX_CHARS = 6000

# --- Upload limits ---

MAX_FILE_MB = 50
MAX_PAGES = 500
PDF_VIEW_ZOOM = 2  # how sharply the PDF viewer draws a page


# --- AI model (DeepSeek) ---

# DeepSeek's Anthropic-compatible endpoint, so the official anthropic SDK can talk to it.
LLM_BASE_URL = "https://api.deepseek.com/anthropic"


def llm_model() -> str:
    """DeepSeek model name. Env EDUMIND_MODEL, default 'deepseek-flash'."""
    return os.getenv("EDUMIND_MODEL", "deepseek-flash")


# Models the student can pick for a notebook (chat, summaries and quizzes):
# the name they see -> the DeepSeek model it calls.
AI_MODELS = {
    "EduMind Flash": "deepseek-flash",
    "EduMind Pro": "deepseek-v4-pro",
}
DEFAULT_AI_MODEL = "EduMind Flash"

LLM_MAX_TOKENS = 1500
# How hard the model thinks before answering: "low" | "medium" | "high". Thinking uses output
# tokens, so a low effort keeps answers fast, cheap and inside LLM_MAX_TOKENS.
LLM_EFFORT = "low"
SUMMARY_DIRECT_LIMIT_CHARS = 120_000
QUIZ_SIZES = (5, 10, 15)
QUIZ_MAX_CHUNKS = 30
QUIZ_TOKENS_PER_QUESTION = 250
QUIZ_AVOID_RECENT = 40  # the notebook's latest questions the AI is asked not to repeat
# Quizzes keep the model's thinking on (the right answer must really be right). Thinking uses
# output tokens too: EduMind Pro thinks for up to about 8000 tokens on a 10-question quiz.
QUIZ_THINKING_TOKENS = 12000
# Summaries come as a PDF. Short = quick review before an exam, detailed = learning the topic.
SUMMARY_WORDS = {"short": (250, 450), "detailed": (1300, 2000)}  # what the AI is asked to write
SUMMARY_PAGES = {"short": (1, 2), "detailed": (3, 5)}  # PDF pages; a longer PDF is shortened once
# Summaries are written with thinking off: thinking sometimes used the whole limit and cut the
# summary short. Without it all these tokens go to the text (a 2000-word summary is about 3000).
SUMMARY_MAX_TOKENS = {"short": 4000, "detailed": 8000}
SUMMARY_PDF_PAPER = "a4"

# USD per million tokens (cache-miss input), DeepSeek peak prices as of Dec 2026.
# Off-peak hours cost half. Check https://api-docs.deepseek.com/quick_start/pricing
MODEL_PRICES_PER_MTOK = {
    "deepseek-flash": {"input": 0.30, "output": 1.20},
    "deepseek-v4-pro": {"input": 1.32, "output": 3.96},
}


def get_api_key() -> str:
    """Return the DeepSeek API key from the environment, or raise a friendly error if missing."""
    key = os.getenv("DEEPSEEK_API_KEY")
    if not key or key == "your-key-here":
        raise EduMindError(
            "The DeepSeek API key is missing. Add DEEPSEEK_API_KEY to your .env file.", "config"
        )
    return key


# --- Form limits ---

NOTEBOOK_NAME_MAX = 60
FIRST_NAME_MAX = 50
PASSWORD_MIN_LENGTH = 8
