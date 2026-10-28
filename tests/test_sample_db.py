"""The committed sample database must match schema.sql, so it never shows old tables."""

import sqlite3
from pathlib import Path

from edumind import config
from edumind.db.connection import SCHEMA_PATH

REPO_ROOT = Path(__file__).resolve().parent.parent


def _columns(conn: sqlite3.Connection) -> dict[str, list[str]]:
    """Map each table name to its column names."""
    tables = [
        row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name != 'sqlite_sequence'"
        )
    ]
    return {t: [col[1] for col in conn.execute(f"PRAGMA table_info({t})")] for t in tables}


def test_sample_db_matches_schema() -> None:
    """Same tables and columns as a fresh schema.sql. If this fails: python scripts/make_sample_db.py"""
    sample = sqlite3.connect(REPO_ROOT / config.sample_db_path())
    fresh = sqlite3.connect(":memory:")
    fresh.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    try:
        assert _columns(sample) == _columns(fresh)
    finally:
        sample.close()
        fresh.close()


def test_sample_db_has_demo_rows() -> None:
    """Every table has at least one row to look at."""
    conn = sqlite3.connect(REPO_ROOT / config.sample_db_path())
    try:
        for table in _columns(conn):
            assert conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] > 0, table
    finally:
        conn.close()
