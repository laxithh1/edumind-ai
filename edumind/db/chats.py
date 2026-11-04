"""Database functions for chat messages: save, list and clear."""

import json

from edumind.db.connection import get_connection, utc_now
from edumind.db.notebooks import get_notebook, touch_notebook
from edumind.errors import EduMindError
from edumind.models import Citation


def add_message(
    user_id: int, notebook_id: int, role: str, content: str, citations: list[Citation] | None = None
) -> int:
    """Save one chat message in the student's notebook and return its id."""
    get_notebook(user_id, notebook_id)
    if role not in ("user", "assistant"):
        raise EduMindError("Invalid message role.", "chats")
    citations_json = json.dumps([c.to_dict() for c in citations or []])
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO messages (notebook_id, user_id, role, content, citations_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (notebook_id, user_id, role, content, citations_json, utc_now()),
        )
        conn.commit()
        message_id = cur.lastrowid
        assert message_id is not None
    finally:
        conn.close()
    touch_notebook(notebook_id)
    return message_id


def list_messages(user_id: int, notebook_id: int, limit: int = 200) -> list[dict]:
    """The newest messages of the student's notebook (up to limit), oldest first."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT id, role, content, citations_json, created_at
            FROM messages
            WHERE notebook_id = ? AND user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (notebook_id, user_id, limit),
        ).fetchall()
    finally:
        conn.close()
    messages = []
    for row in reversed(rows):
        citations = [Citation.from_dict(item) for item in json.loads(row["citations_json"] or "[]")]
        messages.append(
            {
                "id": row["id"],
                "role": row["role"],
                "content": row["content"],
                "citations": citations,
                "created_at": row["created_at"],
            }
        )
    return messages


def clear_messages(user_id: int, notebook_id: int) -> int:
    """Delete the chat of the student's notebook and return how many messages were deleted."""
    get_notebook(user_id, notebook_id)
    conn = get_connection()
    try:
        cur = conn.execute(
            "DELETE FROM messages WHERE notebook_id = ? AND user_id = ?", (notebook_id, user_id)
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
