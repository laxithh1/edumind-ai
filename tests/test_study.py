"""Tests for T-26: summary, quiz and score database functions."""

from pathlib import Path
from typing import Callable

import pytest

from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.study import (
    clear_quizzes,
    clear_summaries,
    count_quizzes,
    get_quiz,
    latest_attempt,
    list_attempts,
    list_quizzes,
    list_summaries,
    recent_quiz_questions,
    save_attempt,
    save_quiz,
    save_summary,
)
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


def test_clear_summaries(owner: tuple[int, int]) -> None:
    """clear_summaries returns 2 and leaves another notebook's summary alone."""
    other_notebook = create_notebook(owner[0], "Networks")
    save_summary(*owner, "notebook", None, "short", "a", [])
    save_summary(*owner, "notebook", None, "short", "b", [])
    save_summary(owner[0], other_notebook, "notebook", None, "short", "c", [])
    assert clear_summaries(*owner) == 2
    assert list_summaries(*owner) == []
    assert len(list_summaries(owner[0], other_notebook)) == 1


def test_clear_quizzes_removes_scores(owner: tuple[int, int]) -> None:
    """clear_quizzes returns 1, and the quiz, its count and its score are gone."""
    quiz_id = save_quiz(*owner, "Quiz", _questions())
    save_attempt(owner[0], quiz_id, [0, None], score=1, total=2)
    assert count_quizzes(*owner) == 1
    assert clear_quizzes(*owner) == 1
    assert count_quizzes(*owner) == 0
    assert list_attempts(*owner) == []
    with pytest.raises(EduMindError, match="Quiz not found."):
        get_quiz(owner[0], quiz_id)


@pytest.mark.parametrize("function", [clear_summaries, clear_quizzes, count_quizzes])
def test_other_user_blocked_from_clearing(owner: tuple[int, int], function: Callable[[int, int], int]) -> None:
    """Another user can't clear or count this notebook's summaries or quizzes."""
    quiz_id = save_quiz(*owner, "Quiz", _questions())
    save_summary(*owner, "notebook", None, "short", "a", [])
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Notebook not found."):
        function(other, owner[1])
    assert get_quiz(owner[0], quiz_id)["id"] == quiz_id
    assert len(list_summaries(*owner)) == 1


def test_list_quizzes_with_tries(owner: tuple[int, int]) -> None:
    """Quizzes come newest first, with their size, number of tries, last and best score."""
    user_id, notebook_id = owner
    first = save_quiz(user_id, notebook_id, "First", _questions())
    second = save_quiz(user_id, notebook_id, "Second", _questions())
    save_attempt(user_id, first, [1, 0], 0, 2)
    save_attempt(user_id, first, [0, 3], 2, 2)
    save_attempt(user_id, first, [0, 0], 1, 2)
    listed = list_quizzes(user_id, notebook_id)
    assert [item["id"] for item in listed] == [second, first]
    assert listed[0] | {"created_at": None} == {
        "id": second, "title": "Second", "created_at": None, "question_count": 2,
        "tries": 0, "last_score": None, "best_score": None,
    }
    assert (listed[1]["tries"], listed[1]["last_score"], listed[1]["best_score"]) == (3, 1, 2)


def test_latest_attempt(owner: tuple[int, int]) -> None:
    """The last try's answers and score come back; a quiz never taken gives None."""
    user_id, notebook_id = owner
    quiz_id = save_quiz(user_id, notebook_id, "Quiz", _questions())
    assert latest_attempt(user_id, quiz_id) is None
    save_attempt(user_id, quiz_id, [1, 0], 0, 2)
    save_attempt(user_id, quiz_id, [0, None], 1, 2)
    last = latest_attempt(user_id, quiz_id)
    assert (last["answers"], last["score"], last["total"]) == ([0, None], 1, 2)


def test_recent_quiz_questions(owner: tuple[int, int]) -> None:
    """The latest quizzes' questions, newest quiz first, cut to the limit."""
    user_id, notebook_id = owner
    save_quiz(user_id, notebook_id, "Old", _questions())
    save_quiz(user_id, notebook_id, "New", [QuizQuestion("Q3?", ["a", "b", "c", "d"], 0, "Because.")])
    assert recent_quiz_questions(user_id, notebook_id, 10) == ["Q3?", "Q1?", "Q2?"]
    assert recent_quiz_questions(user_id, notebook_id, 2) == ["Q3?", "Q1?"]


def test_other_student_cant_see_quizzes_or_tries(owner: tuple[int, int]) -> None:
    """Another student can't list the quizzes, read a try, or see the questions of this notebook."""
    user_id, notebook_id = owner
    quiz_id = save_quiz(user_id, notebook_id, "Quiz", _questions())
    save_attempt(user_id, quiz_id, [0, 3], 2, 2)
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Notebook not found."):
        list_quizzes(other, notebook_id)
    with pytest.raises(EduMindError, match="Quiz not found."):
        latest_attempt(other, quiz_id)
    with pytest.raises(EduMindError, match="Notebook not found."):
        recent_quiz_questions(other, notebook_id, 10)
