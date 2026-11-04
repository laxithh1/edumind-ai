"""Tests for T-16: source and chunk database functions."""

from pathlib import Path

import pytest

from edumind.db.chunks import add_chunks, delete_chunks_for_source, get_chunk_ids_for_source, get_chunks_by_ids
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.sources import (
    add_source,
    count_ready_sources,
    get_source,
    list_sources,
    set_source_ready,
    set_source_status,
)
from edumind.db.users import create_user
from edumind.errors import EduMindError
from edumind.models import Chunk


@pytest.fixture
def owner(tmp_data: Path) -> tuple[int, int]:
    """A user with a notebook. Returns (user id, notebook id)."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    return user_id, create_notebook(user_id, "Databases")


@pytest.fixture
def other_user(owner: tuple[int, int]) -> int:
    """A second user, who owns nothing of the first user's."""
    return create_user("Ali", "ali@example.com", "hash")


def _three_chunks(source_id: int) -> list[Chunk]:
    """Three chunks on pages 1 to 3."""
    return [Chunk(source_id, page, page - 1, f"text {page}") for page in (1, 2, 3)]


def test_add_source_is_processing_and_listed(owner: tuple[int, int]) -> None:
    """add_source gives status 'processing' and appears in list_sources."""
    user_id, notebook_id = owner
    source_id = add_source(user_id, notebook_id, "a.pdf", "path/a.pdf")
    sources = list_sources(user_id, notebook_id)
    assert [s["id"] for s in sources] == [source_id]
    assert sources[0]["status"] == "processing"


def test_list_sources_other_user_blocked(owner: tuple[int, int], other_user: int) -> None:
    """User B can't list the sources of user A's notebook."""
    with pytest.raises(EduMindError, match="Notebook not found."):
        list_sources(other_user, owner[1])


def test_get_source_other_user_blocked(owner: tuple[int, int], other_user: int) -> None:
    """User B can't read user A's source."""
    source_id = add_source(owner[0], owner[1], "a.pdf", "path/a.pdf")
    with pytest.raises(EduMindError, match="Source not found."):
        get_source(other_user, source_id)


def test_set_source_ready(owner: tuple[int, int]) -> None:
    """set_source_ready stores the page count and counts as ready."""
    user_id, notebook_id = owner
    source_id = add_source(user_id, notebook_id, "a.pdf", "path/a.pdf")
    set_source_ready(source_id, 12)
    source = get_source(user_id, source_id)
    assert source["status"] == "ready"
    assert source["page_count"] == 12
    assert count_ready_sources(user_id, notebook_id) == 1


def test_set_source_status(owner: tuple[int, int]) -> None:
    """'no_text' and its message are stored; an unknown status is refused."""
    user_id, notebook_id = owner
    source_id = add_source(user_id, notebook_id, "a.pdf", "path/a.pdf")
    set_source_status(source_id, "no_text", "msg")
    source = get_source(user_id, source_id)
    assert source["status"] == "no_text"
    assert source["error_message"] == "msg"
    with pytest.raises(EduMindError, match="Invalid source status."):
        set_source_status(source_id, "weird", "x")


def test_add_chunks_returns_ids_in_order(owner: tuple[int, int]) -> None:
    """add_chunks with 3 chunks returns 3 ids in order."""
    source_id = add_source(owner[0], owner[1], "a.pdf", "path/a.pdf")
    ids = add_chunks(owner[1], _three_chunks(source_id))
    assert len(ids) == 3
    assert ids == sorted(ids)


def test_get_chunks_by_ids(owner: tuple[int, int]) -> None:
    """get_chunks_by_ids returns file_name and page_number for each id."""
    source_id = add_source(owner[0], owner[1], "a.pdf", "path/a.pdf")
    ids = add_chunks(owner[1], _three_chunks(source_id))
    found = get_chunks_by_ids(ids)
    for page, chunk_id in enumerate(ids, start=1):
        assert found[chunk_id]["file_name"] == "a.pdf"
        assert found[chunk_id]["page_number"] == page


def test_delete_chunks_for_source(owner: tuple[int, int]) -> None:
    """delete_chunks_for_source returns 3 and no chunk ids are left."""
    source_id = add_source(owner[0], owner[1], "a.pdf", "path/a.pdf")
    add_chunks(owner[1], _three_chunks(source_id))
    assert delete_chunks_for_source(source_id) == 3
    assert get_chunk_ids_for_source(source_id) == []
