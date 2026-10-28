"""SQLite connection helpers. Every database function gets its connection from here."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from edumind import config
from edumind.errors import EduMindError

SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def get_connection() -> sqlite3.Connection:
    """Open the database with foreign keys on and rows that work like dicts."""
    path = config.db_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
    except (sqlite3.Error, OSError) as exc:
        raise EduMindError(
            "Could not open the database. Check that the data folder can be written to.", "db"
        ) from exc
    return conn


def init_db() -> None:
    """Create every table and index from schema.sql. Safe to call many times."""
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    conn = get_connection()
    try:
        conn.executescript(schema)
        conn.commit()
    finally:
        conn.close()


def utc_now() -> str:
    """Current UTC time as an ISO string, for created_at and updated_at."""
    return datetime.now(timezone.utc).isoformat()
