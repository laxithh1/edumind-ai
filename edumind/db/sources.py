"""Database functions for uploaded files ("sources")."""

from edumind.db.connection import get_connection, utc_now
from edumind.db.notebooks import get_notebook, touch_notebook
from edumind.errors import EduMindError


def add_source(user_id: int, notebook_id: int, file_name: str, stored_path: str) -> int:
    """Add a source to the student's notebook with status 'processing' and return its id."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO sources (notebook_id, user_id, file_name, stored_path, status, created_at)
            VALUES (?, ?, ?, ?, 'processing', ?)
            """,
            (notebook_id, user_id, file_name, stored_path, utc_now()),
        )
        conn.commit()
        source_id = cur.lastrowid
        assert source_id is not None
    finally:
        conn.close()
    touch_notebook(notebook_id)
    return source_id


def list_sources(user_id: int, notebook_id: int) -> list[dict]:
    """List the sources of the student's notebook, oldest first."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, file_name, page_count, status, error_message, created_at
            FROM sources
            WHERE notebook_id = ? AND user_id = ?
            ORDER BY created_at, id
            """,
            (notebook_id, user_id),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_source(user_id: int, source_id: int) -> dict:
    """Get one source with all its columns, or raise if it is missing or someone else's."""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM sources WHERE id = ? AND user_id = ?", (source_id, user_id)
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        raise EduMindError("Source not found.", "sources")
    return dict(row)


def set_source_ready(source_id: int, page_count: int) -> None:
    """Mark a source as ready. Called by the indexer after ownership was checked."""
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE sources SET status = 'ready', page_count = ?, error_message = NULL WHERE id = ?",
            (page_count, source_id),
        )
        conn.commit()
    finally:
        conn.close()


def set_source_status(source_id: int, status: str, error_message: str) -> None:
    """Mark a source as 'failed' or 'no_text' with the reason. Called by the indexer."""
    if status not in ("failed", "no_text"):
        raise EduMindError("Invalid source status.", "sources")
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE sources SET status = ?, error_message = ? WHERE id = ?",
            (status, error_message, source_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete_source_row(user_id: int, source_id: int) -> None:
    """Delete a source owned by the student (its chunks go with it)."""
    get_source(user_id, source_id)
    conn = get_connection()
    try:
        conn.execute("DELETE FROM sources WHERE id = ? AND user_id = ?", (source_id, user_id))
        conn.commit()
    finally:
        conn.close()


def count_ready_sources(user_id: int, notebook_id: int) -> int:
    """How many sources of the student's notebook are ready to use."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT COUNT(*) AS total FROM sources WHERE notebook_id = ? AND user_id = ? AND status = 'ready'",
            (notebook_id, user_id),
        ).fetchone()
        return row["total"]
    finally:
        conn.close()
