"""Tests for T-05: the database connection and tables."""

import sqlite3
from pathlib import Path

import pytest

from edumind.db.connection import get_connection, init_db, utc_now

EXPECTED_TABLES = {
    "users", "notebooks", "sources", "chunks",
    "messages", "summaries", "quizzes", "quiz_attempts",
}


def test_init_db_creates_exactly_the_tables(tmp_data: Path) -> None:
    """After init_db() the 8 tables exist and no others."""
    init_db()
    conn = get_connection()
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name != 'sqlite_sequence'"
    ).fetchall()
    conn.close()
    assert {row["name"] for row in rows} == EXPECTED_TABLES


def test_init_db_twice_is_safe(tmp_data: Path) -> None:
    """Calling init_db() twice raises no error."""
    init_db()
    init_db()


def test_foreign_keys_are_on(tmp_data: Path) -> None:
    """A new connection has foreign keys switched on."""
    conn = get_connection()
    value = conn.execute("PRAGMA foreign_keys").fetchone()[0]
    conn.close()
    assert value == 1


def test_deleting_user_deletes_notebooks(tmp_data: Path) -> None:
    """Deleting a user also deletes that user's notebooks (cascade)."""
    init_db()
    conn = get_connection()
    now = utc_now()
    cur = conn.execute(
        "INSERT INTO users (first_name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
        ("Sara", "sara@example.com", "hash", now),
    )
    user_id = cur.lastrowid
    conn.execute(
        "INSERT INTO notebooks (user_id, name, created_at, updated_at) VALUES (?, ?, ?, ?)",
        (user_id, "Databases", now, now),
    )
    conn.commit()
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    count = conn.execute("SELECT COUNT(*) FROM notebooks").fetchone()[0]
    conn.close()
    assert count == 0


def test_email_is_unique_ignoring_case(tmp_data: Path) -> None:
    """An email that differs only in upper/lower case counts as a duplicate."""
    init_db()
    conn = get_connection()
    sql = "INSERT INTO users (first_name, email, password_hash, created_at) VALUES (?, ?, ?, ?)"
    conn.execute(sql, ("A", "A@x.com", "hash", utc_now()))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(sql, ("B", "a@x.com", "hash", utc_now()))
    conn.close()
