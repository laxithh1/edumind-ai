"""Tests for fixing typos in a question with the course's own words, so the right page is still found."""

from pathlib import Path

import pytest

from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.rag import answerer, indexer
from edumind.rag.spelling import correct_question, course_vocabulary
from tests.fakes import FakeLLM

COURSE = [
    {"file_name": "se.pdf", "page_number": 1, "text": "1.1 Definition\nSoftware engineering is a systematic approach."},
    {"file_name": "se.pdf", "page_number": 2, "text": "Non-functional requirements describe quality.\nBlack box testing"},
]


@pytest.mark.parametrize(
    "typed, fixed",
    [
        ("what is softwreengnering in short", "what is software engineering in short"),
        ("what is sofware enginering", "what is software engineering"),
        ("what are non-functinal requirments", "what are non-functional requirements"),
        ("tell me about blak box testing", "tell me about black box testing"),
    ],
)
def test_typos_are_fixed_with_course_words(typed: str, fixed: str) -> None:
    """Misspelled and glued-together words become the course's words."""
    assert correct_question(typed, course_vocabulary(COURSE)) == fixed


@pytest.mark.parametrize(
    "question", ["what is software engineering", "hi how are you", "make me a study plan", "thanks that helped"]
)
def test_correct_questions_are_left_alone(question: str) -> None:
    """Questions without typos (or with no course words at all) don't change."""
    assert correct_question(question, course_vocabulary(COURSE)) == question


def test_no_vocabulary_changes_nothing() -> None:
    """With an empty notebook there is nothing to fix with."""
    assert correct_question("softwreengnering", {}) == "softwreengnering"


@pytest.fixture
def library(tmp_data: Path, fixtures_dir: Path) -> tuple[int, int]:
    """sample.pdf (Databases) indexed. Returns (user id, notebook id)."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    notebook_id = create_notebook(user_id, "Databases")
    indexer.index_source(user_id, notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    return user_id, notebook_id


def test_misspelled_question_still_finds_the_page(library: tuple[int, int]) -> None:
    """'what is a primery kye' finds page 5 (the primary key page) and sends it to the AI."""
    fake = FakeLLM("A primary key uniquely identifies each row [1].")
    answer = answerer.answer_question(*library, "what is a primery kye", llm=fake)
    assert "(sample.pdf, p. 5)" in fake.calls[0]["system"]
    assert answer.citations[0].page_number == 5


def test_typo_search_never_loses_what_the_original_found(library: tuple[int, int]) -> None:
    """The original question is searched too, so every page it finds is still sent."""
    question = "what does the SELECT statement do"
    fake = FakeLLM("It reads data [1].")
    answerer.answer_question(*library, question, llm=fake)
    assert "(sample.pdf, p. 7)" in fake.calls[0]["system"]
