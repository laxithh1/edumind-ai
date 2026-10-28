"""Build sample_data/edumind_sample.db: the real tables filled with a few demo rows.

The file is committed so everyone can open it (DB Browser for SQLite, or the VS Code
"SQLite Viewer" extension) and see what the database looks like. The app never writes to it.

Run from the repo root after schema.sql changes:  python scripts/make_sample_db.py
"""

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from edumind import config  # noqa: E402
from edumind.db.connection import SCHEMA_PATH  # noqa: E402

NOW = "2026-10-28T09:00:00+00:00"  # fixed time so rebuilding gives the same rows

# Demo only: these are not real password hashes and nobody can log in with them.
USERS = [
    (1, "Ayse", "ayse@example.com", "demo-not-a-real-hash"),
    (2, "Mehmet", "mehmet@example.com", "demo-not-a-real-hash"),
]

NOTEBOOKS = [
    (1, 1, "Biology 101"),
    (2, 1, "Database Systems"),
    (3, 2, "Physics"),
]

SOURCES = [
    (1, 1, 1, "cell_biology.pdf", "data/uploads/1/cell_biology.pdf", 12, "ready", None),
    (2, 2, 1, "sql_basics.pdf", "data/uploads/1/sql_basics.pdf", 8, "ready", None),
    (3, 2, 1, "scanned_notes.pdf", "data/uploads/1/scanned_notes.pdf", 3, "no_text", None),
    (4, 3, 2, "broken.pdf", "data/uploads/2/broken.pdf", 0, "failed", "The file is not a valid PDF."),
]

CHUNKS = [
    (1, 1, 1, 0, "The cell is the basic unit of life. All living things are made of cells."),
    (1, 1, 2, 1, "Mitochondria produce most of the cell's energy in the form of ATP."),
    (2, 2, 1, 0, "A primary key uniquely identifies each row in a table."),
    (2, 2, 3, 1, "A foreign key links a row to a row in another table."),
]

CITE_MITO = json.dumps([{"source_id": 1, "file_name": "cell_biology.pdf", "page": 2}])

MESSAGES = [
    (1, 1, "user", "What do mitochondria do?", None),
    (1, 1, "assistant", "Mitochondria produce most of the cell's energy as ATP [cell_biology.pdf, p. 2].", CITE_MITO),
]

QUIZ_QUESTIONS = json.dumps([
    {
        "question": "What does a primary key do?",
        "options": ["Links two tables", "Uniquely identifies a row", "Sorts the table", "Deletes rows"],
        "answer": 1,
        "source_id": 2,
        "page": 1,
    }
])


def build(path: Path) -> None:
    """Delete the old file and write a fresh sample database at path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.executemany(
            "INSERT INTO users (id, first_name, email, password_hash, created_at) VALUES (?, ?, ?, ?, ?)",
            [row + (NOW,) for row in USERS],
        )
        conn.executemany(
            "INSERT INTO notebooks (id, user_id, name, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            [row + (NOW, NOW) for row in NOTEBOOKS],
        )
        conn.executemany(
            "INSERT INTO sources (id, notebook_id, user_id, file_name, stored_path, page_count,"
            " status, error_message, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [row + (NOW,) for row in SOURCES],
        )
        conn.executemany(
            "INSERT INTO chunks (source_id, notebook_id, page_number, chunk_index, text)"
            " VALUES (?, ?, ?, ?, ?)",
            CHUNKS,
        )
        conn.executemany(
            "INSERT INTO messages (notebook_id, user_id, role, content, citations_json, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            [row + (NOW,) for row in MESSAGES],
        )
        conn.execute(
            "INSERT INTO summaries (notebook_id, user_id, scope, source_ids_json, length, content,"
            " citations_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (1, 1, "source", "[1]", "short", "Cells are the unit of life; mitochondria make ATP.", CITE_MITO, NOW),
        )
        conn.execute(
            "INSERT INTO quizzes (id, notebook_id, user_id, title, questions_json, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (1, 2, 1, "SQL basics quiz", QUIZ_QUESTIONS, NOW),
        )
        conn.execute(
            "INSERT INTO quiz_attempts (quiz_id, user_id, answers_json, score, total, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (1, 1, "[1]", 1, 1, NOW),
        )
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    target = config.sample_db_path()
    build(target)
    print(f"Wrote {target}")
