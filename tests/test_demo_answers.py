"""Tests for the presentation mock (demo-mock branch only)."""

from pathlib import Path

import pytest

from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.errors import EduMindError
from edumind.rag import answerer, indexer


@pytest.fixture
def owner(tmp_data: Path, fixtures_dir: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    """Demo mode on, and a user with sample.pdf indexed. Returns (user id, notebook id)."""
    monkeypatch.setenv("EDUMIND_DEMO_MODE", "1")
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    notebook_id = create_notebook(user_id, "Databases")
    indexer.index_source(user_id, notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    return user_id, notebook_id


@pytest.mark.parametrize(
    ("question", "pages", "phrase_on_first_page"),
    [
        ("What is a database?", [2, 3], "organized collection of data"),
        ("What is the difference between a primary key and a foreign key?", [5, 6], "uniquely identifies"),
        ("Which SQL statements read and change data?", [7, 8], "SELECT statement"),
        ("What is normalization?", [9, 10], "reducing data redundancy"),
        ("What does ACID stand for?", [11], "Atomicity"),
    ],
)
def test_scripted_question(owner: tuple[int, int], question: str, pages: list[int], phrase_on_first_page: str) -> None:
    """Each of the 5 questions is answered and cites the real passage from the right pages."""
    answer = answerer.answer_question(*owner, question)
    assert answer.found is True
    assert [citation.page_number for citation in answer.citations] == pages
    assert phrase_on_first_page in answer.citations[0].text
    for citation in answer.citations:
        assert f"[{citation.number}]" in answer.text


def test_other_question_is_not_found(owner: tuple[int, int]) -> None:
    """A question outside the PDF gets the not-found message."""
    answer = answerer.answer_question(*owner, "What is the capital of France?")
    assert answer.found is False
    assert answer.text == answerer.NOT_FOUND_TEXT
    assert answer.citations == []


def test_notebook_without_the_pdf_is_not_found(owner: tuple[int, int]) -> None:
    """A scripted question in a notebook without sample.pdf is not found."""
    empty = create_notebook(owner[0], "Empty")
    assert answerer.answer_question(owner[0], empty, "What does ACID stand for?").found is False


def test_other_user_blocked(owner: tuple[int, int]) -> None:
    """Demo mode still checks who owns the notebook."""
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Notebook not found."):
        answerer.answer_question(other, owner[1], "What does ACID stand for?")
