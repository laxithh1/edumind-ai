"""Tests for T-18: the indexer."""

from pathlib import Path

import pytest

from edumind import config
from edumind.db.chunks import get_chunk_ids_for_source, get_chunks_by_ids
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook, get_notebook
from edumind.db.sources import get_source
from edumind.db.users import create_user
from edumind.errors import EduMindError
from edumind.rag import indexer, vector_store
from edumind.rag.embedder import embed_query


@pytest.fixture
def owner(tmp_data: Path) -> tuple[int, int]:
    """A user with a notebook. Returns (user id, notebook id)."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    return user_id, create_notebook(user_id, "Databases")


def _index(owner: tuple[int, int], fixtures_dir: Path, name: str, progress=None) -> dict:
    """Index one fixture PDF into the owner's notebook."""
    return indexer.index_source(owner[0], owner[1], name, (fixtures_dir / name).read_bytes(), progress)


def test_index_sample_pdf(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """sample.pdf ends ready with 12 pages, 12 chunks, 12 vectors and a stored file."""
    source = _index(owner, fixtures_dir, "sample.pdf")
    assert source["status"] == "ready"
    assert source["page_count"] == 12
    assert len(get_chunk_ids_for_source(source["id"])) == 12
    assert vector_store.count(owner[1]) == 12
    assert Path(source["stored_path"]).exists()


def test_search_after_indexing(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """Searching the primary key question gives a top chunk on page 5."""
    _index(owner, fixtures_dir, "sample.pdf")
    vector = embed_query("What uniquely identifies each row in a table?")
    top_id = vector_store.search(owner[1], vector, 1)[0][0]
    assert get_chunks_by_ids([top_id])[top_id]["page_number"] == 5


def test_scanned_pdf_is_no_text(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """scanned.pdf gets status no_text and the matching message."""
    source = _index(owner, fixtures_dir, "scanned.pdf")
    assert source["status"] == "no_text"
    assert source["error_message"].startswith("No readable text found")


def test_broken_pdf_is_failed(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """not_a_pdf.pdf gets status failed and the matching message."""
    source = _index(owner, fixtures_dir, "not_a_pdf.pdf")
    assert source["status"] == "failed"
    assert source["error_message"] == "This file isn't a valid PDF."


def test_progress_ends_at_one(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """The progress callback's values end with 1.0."""
    values = []
    _index(owner, fixtures_dir, "sample.pdf", lambda value, message: values.append(value))
    assert values[-1] == 1.0


def test_remove_source(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """remove_source leaves no chunks, no vectors, no file and no source row."""
    source = _index(owner, fixtures_dir, "sample.pdf")
    indexer.remove_source(owner[0], source["id"])
    assert get_chunk_ids_for_source(source["id"]) == []
    assert vector_store.count(owner[1]) == 0
    assert not Path(source["stored_path"]).exists()
    with pytest.raises(EduMindError, match="Source not found."):
        get_source(owner[0], source["id"])


def test_other_user_cannot_index(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """User B indexing into user A's notebook is refused."""
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Notebook not found."):
        _index((other, owner[1]), fixtures_dir, "sample.pdf")


def test_delete_notebook_data(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """delete_notebook_data removes the notebook, its index file and its upload folder."""
    _index(owner, fixtures_dir, "sample.pdf")
    indexer.delete_notebook_data(*owner)
    with pytest.raises(EduMindError, match="Notebook not found."):
        get_notebook(*owner)
    assert not (config.index_dir() / f"notebook_{owner[1]}.faiss").exists()
    assert not (config.upload_dir() / f"user_{owner[0]}" / f"notebook_{owner[1]}").exists()
