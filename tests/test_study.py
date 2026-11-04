"""Tests for T-26: summary, quiz and score database functions."""

from pathlib import Path

import pytest

from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.study import get_quiz, list_attempts, list_summaries, save_attempt, save_quiz, save_summary
from edumind.db.users import create_user
from edumind.errors import EduMindError
from edumind.models import Citation, QuizQuestion

CITATION = Citation(1, "sample.pdf", 5, "A primary key…")


@pytest.fixture
def owner(tmp_data: Path) -> tuple[int, int]:
    """A user with a notebook. Returns (user id, notebook id)."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    return user_id, create_notebook(user_id, "Databases")


def _questions() -> list[QuizQuestion]:
    """Two quiz questions, one with a citation."""
    return [
        QuizQuestion("Q1?", ["a", "b", "c", "d"], 0, "Because.", CITATION),
        QuizQuestion("Q2?", ["e", "f", "g", "h"], 3, "Because."),
    ]


def test_summary_round_trip(owner: tuple[int, int]) -> None:
    """A saved summary is read back with the same content and equal citations."""
    save_summary(*owner, "notebook", [1], "short", "## Notes", [CITATION])
    summary = list_summaries(*owner)[0]
    assert summary["content"] == "## Notes"
    assert summary["citations"] == [CITATION]


def test_invalid_summary_length(owner: tuple[int, int]) -> None:
    """Length 'medium' is refused."""
    with pytest.raises(EduMindError, match="Invalid summary options."):
        save_summary(*owner, "notebook", None, "medium", "x", [])


def test_quiz_round_trip(owner: tuple[int, int]) -> None:
    """A saved quiz with 2 questions is read back equal."""
    quiz_id = save_quiz(*owner, "Quiz", _questions())
    assert get_quiz(owner[0], quiz_id)["questions"] == _questions()


def test_get_quiz_other_user_blocked(owner: tuple[int, int]) -> None:
    """Another user can't read the quiz."""
    quiz_id = save_quiz(*owner, "Quiz", _questions())
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Quiz not found."):
        get_quiz(other, quiz_id)


def test_attempt_listed(owner: tuple[int, int]) -> None:
    """save_attempt(score=7, total=10) shows up with the quiz title."""
    quiz_id = save_quiz(*owner, "Quiz", _questions())
    save_attempt(owner[0], quiz_id, [0, None], score=7, total=10)
    attempt = list_attempts(*owner)[0]
    assert (attempt["quiz_title"], attempt["score"], attempt["total"]) == ("Quiz", 7, 10)


def test_list_summaries_other_user_blocked(owner: tuple[int, int]) -> None:
    """Another user can't list the summaries."""
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Notebook not found."):
        list_summaries(other, owner[1])
