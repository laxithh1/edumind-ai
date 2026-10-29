"""Tests for T-15: notebook database functions."""

import time
from pathlib import Path

import pytest

from edumind.db.connection import get_connection, init_db, utc_now
from edumind.db.notebooks import (
    create_notebook,
    delete_notebook,
    get_notebook,
    list_notebooks,
    rename_notebook,
)
from edumind.db.users import create_user
from edumind.errors import EduMindError


def test_create_and_list_notebook(tmp_data: Path) -> None:
    """create_notebook(user, 'Databases') then list_notebooks shows it with source_count 0."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    nb_id = create_notebook(user_id, "Databases")
    notebooks = list_notebooks(user_id)
    assert len(notebooks) == 1
    assert notebooks[0]["id"] == nb_id
    assert notebooks[0]["name"] == "Databases"
    assert notebooks[0]["source_count"] == 0


def test_create_notebook_blank_name_raises(tmp_data: Path) -> None:
    """A blank name raises 'Notebook name must be 1 to 60 characters.'."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    with pytest.raises(EduMindError) as exc_info:
        create_notebook(user_id, "   ")
    assert exc_info.value.user_message == "Notebook name must be 1 to 60 characters."
    assert exc_info.value.where == "notebooks"


def test_create_notebook_long_name_raises(tmp_data: Path) -> None:
    """A 61-character name raises 'Notebook name must be 1 to 60 characters.'."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    with pytest.raises(EduMindError) as exc_info:
        create_notebook(user_id, "a" * 61)
    assert exc_info.value.user_message == "Notebook name must be 1 to 60 characters."
    assert exc_info.value.where == "notebooks"


def test_rename_moves_notebook_to_top(tmp_data: Path) -> None:
    """With notebooks A then B, renaming A moves A to the top of the list."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    nb_a = create_notebook(user_id, "Notebook A")
    time.sleep(0.01)
    nb_b = create_notebook(user_id, "Notebook B")

    notebooks = list_notebooks(user_id)
    assert notebooks[0]["id"] == nb_b
    assert notebooks[1]["id"] == nb_a

    time.sleep(0.01)
    rename_notebook(user_id, nb_a, "Notebook A Renamed")
    notebooks_after = list_notebooks(user_id)
    assert notebooks_after[0]["id"] == nb_a
    assert notebooks_after[0]["name"] == "Notebook A Renamed"


def test_get_notebook_different_user_raises(tmp_data: Path) -> None:
    """get_notebook by a different user raises 'Notebook not found.'."""
    init_db()
    user_1 = create_user("Sara", "sara@example.com", "hash")
    user_2 = create_user("Ali", "ali@example.com", "hash")
    nb_id = create_notebook(user_1, "Databases")
    with pytest.raises(EduMindError) as exc_info:
        get_notebook(user_2, nb_id)
    assert exc_info.value.user_message == "Notebook not found."
    assert exc_info.value.where == "notebooks"


def test_rename_notebook_different_user_raises(tmp_data: Path) -> None:
    """rename_notebook by a different user raises 'Notebook not found.'."""
    init_db()
    user_1 = create_user("Sara", "sara@example.com", "hash")
    user_2 = create_user("Ali", "ali@example.com", "hash")
    nb_id = create_notebook(user_1, "Databases")
    with pytest.raises(EduMindError) as exc_info:
        rename_notebook(user_2, nb_id, "Hacked Name")
    assert exc_info.value.user_message == "Notebook not found."
    assert exc_info.value.where == "notebooks"


def test_delete_notebook_removes_notebook_and_sources(tmp_data: Path) -> None:
    """delete_notebook removes it, and a source row inserted with plain SQL is gone too."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    nb_id = create_notebook(user_id, "Databases")

    conn = get_connection()
    conn.execute(
        "INSERT INTO sources (notebook_id, user_id, file_name, stored_path, status, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (nb_id, user_id, "db_lecture.pdf", "uploads/db_lecture.pdf", "ready", utc_now()),
    )
    conn.commit()
    conn.close()

    delete_notebook(user_id, nb_id)

    with pytest.raises(EduMindError) as exc_info:
        get_notebook(user_id, nb_id)
    assert exc_info.value.user_message == "Notebook not found."

    conn = get_connection()
    sources = conn.execute("SELECT id FROM sources WHERE notebook_id = ?", (nb_id,)).fetchall()
    conn.close()
    assert len(sources) == 0

