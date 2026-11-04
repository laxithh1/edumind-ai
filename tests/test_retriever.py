"""Tests for T-22: the retriever."""

from pathlib import Path

import pytest

from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.errors import EduMindError
from edumind.rag import indexer
from edumind.rag.retriever import retrieve

PK_QUESTION = "What uniquely identifies each row in a table?"


@pytest.fixture
def library(tmp_data: Path, fixtures_dir: Path) -> dict:
    """A user with sample.pdf and second.pdf indexed into one notebook."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    notebook_id = create_notebook(user_id, "Databases")
    ids = {}
    for name in ("sample.pdf", "second.pdf"):
        source = indexer.index_source(user_id, notebook_id, name, (fixtures_dir / name).read_bytes())
        ids[name] = source["id"]
    return {"user_id": user_id, "notebook_id": notebook_id, "ids": ids}


def test_primary_key_question(library: dict) -> None:
    """The primary key question finds sample.pdf page 5 first."""
    first = retrieve(library["user_id"], library["notebook_id"], PK_QUESTION)[0]
    assert (first.file_name, first.page_number) == ("sample.pdf", 5)


def test_tcp_question(library: dict) -> None:
    """The TCP question finds second.pdf page 3 first."""
    first = retrieve(library["user_id"], library["notebook_id"], "What does TCP provide?")[0]
    assert (first.file_name, first.page_number) == ("second.pdf", 3)


def test_source_filter(library: dict) -> None:
    """With only sample.pdf chosen, nothing comes from second.pdf and there are at most 5."""
    results = retrieve(
        library["user_id"], library["notebook_id"], "What does TCP provide?",
        source_ids=[library["ids"]["sample.pdf"]],
    )
    assert results
    assert len(results) <= 5
    assert all(result.file_name == "sample.pdf" for result in results)


def test_k_and_order(library: dict) -> None:
    """k=3 returns exactly 3 results with scores in descending order."""
    results = retrieve(library["user_id"], library["notebook_id"], PK_QUESTION, k=3)
    scores = [result.score for result in results]
    assert len(results) == 3
    assert scores == sorted(scores, reverse=True)


def test_blank_question(library: dict) -> None:
    """A blank question is refused."""
    with pytest.raises(EduMindError, match="Please type a question."):
        retrieve(library["user_id"], library["notebook_id"], "   ")


def test_other_user_blocked(library: dict) -> None:
    """Another user can't search this notebook."""
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Notebook not found."):
        retrieve(other, library["notebook_id"], PK_QUESTION)


def test_empty_notebook(library: dict) -> None:
    """An empty notebook returns []."""
    empty = create_notebook(library["user_id"], "Empty")
    assert retrieve(library["user_id"], empty, PK_QUESTION) == []
