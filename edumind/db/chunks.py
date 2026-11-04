"""Database functions for chunks. Internal helpers: callers check ownership first (AGENTS.md rule 6)."""

from edumind.db.connection import get_connection
from edumind.models import Chunk

CHUNK_COLUMNS = """
    SELECT c.id, c.source_id, s.file_name, c.page_number, c.chunk_index, c.text
    FROM chunks c
    JOIN sources s ON s.id = c.source_id
"""


def _placeholders(values: list[int]) -> str:
    """A '?, ?, ?' string with one placeholder per value, for SQL IN (...)."""
    return ", ".join("?" for _ in values)


def add_chunks(notebook_id: int, chunks: list[Chunk]) -> list[int]:
    """Insert all chunks in one transaction and return their new ids in the same order."""
    conn = get_connection()
    try:
        ids = []
        for chunk in chunks:
            cur = conn.execute(
                """
                INSERT INTO chunks (source_id, notebook_id, page_number, chunk_index, text)
                VALUES (?, ?, ?, ?, ?)
                """,
                (chunk.source_id, notebook_id, chunk.page_number, chunk.chunk_index, chunk.text),
            )
            ids.append(cur.lastrowid)
        conn.commit()
        return ids
    finally:
        conn.close()


def get_chunks_by_ids(ids: list[int]) -> dict[int, dict]:
    """Load chunks by id, each with its file name. Returns {chunk id: chunk dict}."""
    if not ids:
        return {}
    conn = get_connection()
    try:
        rows = conn.execute(
            CHUNK_COLUMNS + f"WHERE c.id IN ({_placeholders(ids)})", ids
        ).fetchall()
        return {row["id"]: dict(row) for row in rows}
    finally:
        conn.close()


def get_chunks_for_sources(source_ids: list[int]) -> list[dict]:
    """Load every chunk of the given sources, ordered by source and then position."""
    if not source_ids:
        return []
    conn = get_connection()
    try:
        rows = conn.execute(
            CHUNK_COLUMNS
            + f"WHERE c.source_id IN ({_placeholders(source_ids)}) ORDER BY c.source_id, c.chunk_index",
            source_ids,
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_chunk_ids_for_source(source_id: int) -> list[int]:
    """The ids of every chunk of one source."""
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT id FROM chunks WHERE source_id = ? ORDER BY chunk_index", (source_id,)
        ).fetchall()
        return [row["id"] for row in rows]
    finally:
        conn.close()


def delete_chunks_for_source(source_id: int) -> int:
    """Delete every chunk of one source and return how many were deleted."""
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM chunks WHERE source_id = ?", (source_id,))
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
