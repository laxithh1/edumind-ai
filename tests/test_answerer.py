"""Tests for T-23: answers with citations."""

from pathlib import Path

import pytest

from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.rag import indexer
from edumind.rag.answerer import NOT_FOUND_TEXT, answer_question
from tests.fakes import FakeLLM

PK_QUESTION = "What uniquely identifies each row in a table?"


@pytest.fixture
def owner(tmp_data: Path, fixtures_dir: Path) -> tuple[int, int]:
    """A user with sample.pdf indexed. Returns (user id, notebook id)."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    notebook_id = create_notebook(user_id, "Databases")
    indexer.index_source(user_id, notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    return user_id, notebook_id


def test_answer_with_citation(owner: tuple[int, int]) -> None:
    """A reply citing [1] gives a citation to sample.pdf page 5."""
    fake = FakeLLM("A primary key uniquely identifies each row in a table [1].")
    answer = answer_question(*owner, PK_QUESTION, llm=fake)
    assert answer.found is True
    assert answer.citations[0].file_name == "sample.pdf"
    assert answer.citations[0].page_number == 5


def test_system_prompt_contents(owner: tuple[int, int]) -> None:
    """The system prompt carries the passage label and the NOT_FOUND rule."""
    fake = FakeLLM("Answer [1].")
    answer_question(*owner, PK_QUESTION, llm=fake)
    assert "(sample.pdf, p. 5)" in fake.calls[0]["system"]
    assert "NOT_FOUND" in fake.calls[0]["system"]


def test_not_found_reply(owner: tuple[int, int]) -> None:
    """A NOT_FOUND reply becomes the friendly message with no citations."""
    answer = answer_question(*owner, PK_QUESTION, llm=FakeLLM("NOT_FOUND"))
    assert answer.found is False
    assert answer.text == NOT_FOUND_TEXT
    assert answer.citations == []


def test_empty_notebook_skips_llm(owner: tuple[int, int]) -> None:
    """A notebook with no sources answers NOT_FOUND_TEXT without calling the AI."""
    empty = create_notebook(owner[0], "Empty")
    fake = FakeLLM("Should not be used")
    answer = answer_question(owner[0], empty, PK_QUESTION, llm=fake)
    assert answer.text == NOT_FOUND_TEXT
    assert len(fake.calls) == 0


def test_out_of_range_citation_removed(owner: tuple[int, int]) -> None:
    """Only citation 1 is kept and [9] is removed from the text."""
    answer = answer_question(*owner, PK_QUESTION, llm=FakeLLM("Answer [1] and [9]."))
    assert [citation.number for citation in answer.citations] == [1]
    assert "[9]" not in answer.text


def test_model_reaches_llm(owner: tuple[int, int]) -> None:
    """model='deepseek-v4-pro' reaches the fake's recorded call."""
    fake = FakeLLM("Answer [1].")
    answer_question(*owner, PK_QUESTION, llm=fake, model="deepseek-v4-pro")
    assert fake.calls[0]["model"] == "deepseek-v4-pro"


@pytest.mark.live
def test_live_answer(owner: tuple[int, int]) -> None:
    """Real DeepSeek: the same question is found with a citation on page 5."""
    answer = answer_question(*owner, PK_QUESTION)
    assert answer.found is True
    assert 5 in [citation.page_number for citation in answer.citations]
