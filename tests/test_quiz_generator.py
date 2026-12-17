"""Tests for T-28: the quiz generator and grading."""

import json
from pathlib import Path

import pytest

from edumind import config
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.errors import EduMindError
from edumind.models import QuizQuestion
from edumind.rag import indexer
from edumind.rag.quiz_generator import generate_quiz, grade_quiz
from tests.fakes import FakeLLM


@pytest.fixture
def owner(tmp_data: Path, fixtures_dir: Path) -> tuple[int, int]:
    """A user with sample.pdf indexed. Returns (user id, notebook id)."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    notebook_id = create_notebook(user_id, "Databases")
    indexer.index_source(user_id, notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    return user_id, notebook_id


def _quiz_json(count: int) -> str:
    """Valid quiz JSON with count questions."""
    questions = [
        {
            "question": f"Question {i}?",
            "options": ["A", "B", "C", "D"],
            "correct_index": 0,
            "explanation": "Because.",
            "source": 1,
        }
        for i in range(count)
    ]
    return json.dumps({"questions": questions})


def test_valid_quiz(owner: tuple[int, int]) -> None:
    """Valid JSON for 5 gives 5 questions, each with 4 options and a sample.pdf citation."""
    questions = generate_quiz(*owner, 5, llm=FakeLLM(_quiz_json(5)))
    assert len(questions) == 5
    for question in questions:
        assert len(question.options) == 4
        assert question.citation.file_name == "sample.pdf"


def test_quiz_leaves_room_for_thinking(owner: tuple[int, int]) -> None:
    """A 5-question quiz keeps thinking on and asks for 5 x 250 + 4000 = 5250 tokens."""
    fake = FakeLLM(_quiz_json(5))
    generate_quiz(*owner, 5, llm=fake)
    assert fake.calls[0]["think"] is True
    assert fake.calls[0]["max_tokens"] == 5250


def test_json_fences_are_removed(owner: tuple[int, int]) -> None:
    """The same JSON wrapped in ```json fences is still parsed."""
    questions = generate_quiz(*owner, 5, llm=FakeLLM("```json\n" + _quiz_json(5) + "\n```"))
    assert len(questions) == 5


def test_invalid_reply_is_retried(owner: tuple[int, int]) -> None:
    """A question with 3 options triggers a second call, whose valid reply is used."""
    bad = json.loads(_quiz_json(5))
    bad["questions"][0]["options"] = ["A", "B", "C"]
    fake = FakeLLM([json.dumps(bad), _quiz_json(5)])
    questions = generate_quiz(*owner, 5, llm=fake)
    assert len(fake.calls) == 2
    assert len(questions) == 5


def test_two_invalid_replies(owner: tuple[int, int]) -> None:
    """Two invalid replies give the friendly error."""
    with pytest.raises(EduMindError, match="Couldn't create a valid quiz. Please try again."):
        generate_quiz(*owner, 5, llm=FakeLLM("not json"))


def test_invalid_size(owner: tuple[int, int]) -> None:
    """num_questions=7 is refused."""
    with pytest.raises(EduMindError, match="Choose 5, 10 or 15 questions."):
        generate_quiz(*owner, 7, llm=FakeLLM(_quiz_json(7)))


def test_max_chunks(owner: tuple[int, int], monkeypatch: pytest.MonkeyPatch) -> None:
    """With QUIZ_MAX_CHUNKS at 4, the text sent contains [4] and not [5]."""
    monkeypatch.setattr(config, "QUIZ_MAX_CHUNKS", 4)
    fake = FakeLLM(_quiz_json(5))
    generate_quiz(*owner, 5, llm=fake)
    sent = fake.calls[0]["messages"][0]["content"]
    assert "[4]" in sent
    assert "[5]" not in sent


def test_grade_quiz() -> None:
    """Three right, one wrong, one unanswered."""
    questions = [QuizQuestion("Q?", ["a", "b", "c", "d"], index, "Why.") for index in (0, 1, 2, 3, 0)]
    assert grade_quiz(questions, [0, 1, 0, None, 0]) == (3, 5, [True, True, False, False, True])


@pytest.mark.live
def test_live_quiz(owner: tuple[int, int]) -> None:
    """Real DeepSeek: a 5-question quiz on sample.pdf passes every check."""
    questions = generate_quiz(*owner, 5)
    assert len(questions) == 5
    for question in questions:
        assert len(set(question.options)) == 4
        assert 0 <= question.correct_index <= 3
        assert question.explanation.strip()
        assert question.citation is not None
