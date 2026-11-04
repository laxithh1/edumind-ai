"""Database functions for notebooks: create, list, get, rename, delete, and touch."""

from edumind import config
from edumind.db.connection import get_connection, utc_now
from edumind.errors import EduMindError


def _validate_notebook_name(name: str) -> str:
    """Trim and validate notebook name, raising EduMindError if invalid."""
    clean_name = name.strip()
    if not clean_name or len(clean_name) > config.NOTEBOOK_NAME_MAX:
        raise EduMindError(
            f"Notebook name must be 1 to {config.NOTEBOOK_NAME_MAX} characters.",
            "notebooks",
        )
    return clean_name


def create_notebook(user_id: int, name: str) -> int:
    """Create a new notebook for user_id and return its ID."""
    clean_name = _validate_notebook_name(name)
    now = utc_now()
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO notebooks (user_id, name, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (user_id, clean_name, now, now),
        )
        conn.commit()
        notebook_id = cur.lastrowid
        assert notebook_id is not None
        return notebook_id
    finally:
        conn.close()


def list_notebooks(user_id: int) -> list[dict]:
    """List all notebooks for user_id with source_count, most recently updated first."""
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT
                n.id,
                n.name,
                n.created_at,
                n.updated_at,
                COUNT(s.id) AS source_count
            FROM notebooks n
            LEFT JOIN sources s ON s.notebook_id = n.id
            WHERE n.user_id = ?
            GROUP BY n.id
            ORDER BY n.updated_at DESC
            """,
            (user_id,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_notebook(user_id: int, notebook_id: int) -> dict:
    """Get a notebook by ID ensuring user ownership, or raise EduMindError."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT id, user_id, name, created_at, updated_at FROM notebooks WHERE id = ? AND user_id = ?",
            (notebook_id, user_id),
        ).fetchone()
        if row is None:
            raise EduMindError("Notebook not found.", "notebooks")
        return dict(row)
    finally:
        conn.close()


def rename_notebook(user_id: int, notebook_id: int, new_name: str) -> None:
    """Rename a notebook owned by user_id and update updated_at."""
    clean_name = _validate_notebook_name(new_name)
    get_notebook(user_id, notebook_id)

    now = utc_now()
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE notebooks SET name = ?, updated_at = ? WHERE id = ? AND user_id = ?",
            (clean_name, now, notebook_id, user_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_notebook(user_id: int, notebook_id: int) -> None:
    """Delete a notebook owned by user_id (cascade removes sources and child data)."""
    get_notebook(user_id, notebook_id)

    conn = get_connection()
    try:
        conn.execute(
            "DELETE FROM notebooks WHERE id = ? AND user_id = ?",
            (notebook_id, user_id),
        )
        conn.commit()
    finally:
        conn.close()


def touch_notebook(notebook_id: int) -> None:
    """Update a notebook's updated_at timestamp to now."""
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE notebooks SET updated_at = ? WHERE id = ?",
            (utc_now(), notebook_id),
        )
        conn.commit()
    finally:
        conn.close()

