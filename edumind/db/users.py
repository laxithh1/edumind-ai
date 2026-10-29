"""Database functions for users: creating and retrieving student accounts."""

import sqlite3

from edumind.db.connection import get_connection, utc_now
from edumind.errors import EduMindError


def create_user(first_name: str, email: str, password_hash: str) -> int:
    """Insert a new user with cleaned fields and return the new user ID."""
    clean_first_name = first_name.strip()
    clean_email = email.strip().lower()

    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO users (first_name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
            (clean_first_name, clean_email, password_hash, utc_now()),
        )
        conn.commit()
        user_id = cur.lastrowid
        assert user_id is not None
        return user_id
    except sqlite3.IntegrityError as exc:
        raise EduMindError("An account with this email already exists.", "users") from exc
    finally:
        conn.close()


def get_user_by_email(email: str) -> dict | None:
    """Find a user by email (trimmed and case-insensitive). Returns full record or None."""
    clean_email = email.strip().lower()

    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, first_name, email, password_hash, created_at FROM users WHERE email = ?",
            (clean_email,),
        ).fetchone()
        if row is None:
            return None
        return dict(row)
    finally:
        conn.close()


def get_user_by_id(user_id: int) -> dict | None:
    """Find a user by ID without returning password_hash."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, first_name, email, created_at FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        if row is None:
            return None
        return dict(row)
    finally:
        conn.close()

