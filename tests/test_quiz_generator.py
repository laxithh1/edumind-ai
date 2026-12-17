"""Tests for T-28: the quiz generator and grading."""

import json
import re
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
    """A 5-question quiz keeps thinking on and asks for 5 x 250 + 12000 = 13250 tokens.

    Pro thinks for up to about 8000 tokens on a 10-question quiz, so 4000 was too little (empty replies).
    """
    fake = FakeLLM(_quiz_json(5))
    generate_quiz(*owner, 5, llm=fake)
    assert fake.calls[0]["think"] is True
    assert fake.calls[0]["max_tokens"] == 13250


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


def test_first_quiz_has_no_avoid_list(owner: tuple[int, int]) -> None:
    """A notebook's first quiz doesn't mention earlier questions."""
    fake = FakeLLM(_quiz_json(5))
    generate_quiz(*owner, 5, llm=fake)
    assert "already had these questions" not in fake.calls[0]["messages"][0]["content"]


def test_later_quizzes_are_told_the_earlier_questions(owner: tuple[int, int]) -> None:
    """After a saved quiz, the next request lists its questions and allows only a few repeats."""
    from edumind.db.study import save_quiz

    save_quiz(*owner, "Quiz 1", generate_quiz(*owner, 5, llm=FakeLLM(_quiz_json(5))))
    fake = FakeLLM(_quiz_json(10))
    generate_quiz(*owner, 10, llm=fake)
    sent = fake.calls[0]["messages"][0]["content"]
    assert "The student already had these questions in earlier quizzes." in sent
    assert "At most 2 of your questions may cover a fact listed here." in " ".join(sent.split())
    first_question = json.loads(_quiz_json(5))["questions"][0]["question"]
    assert f"- {first_question}" in sent


def test_passages_come_in_a_different_order_each_quiz(owner: tuple[int, int]) -> None:
    """Different random seeds give the passages in different orders; the same seed, the same order."""
    import random

    def order(seed: int) -> list[str]:
        fake = FakeLLM(_quiz_json(5))
        generate_quiz(*owner, 5, llm=fake, rng=random.Random(seed))
        return re.findall(r"\(sample\.pdf, p\. (\d+)\)", fake.calls[0]["messages"][0]["content"])

    assert order(1) == order(1)
    assert order(1) != order(2)
    assert sorted(order(1), key=int) == sorted(order(2), key=int)  # same passages, different order


def test_prompt_asks_for_varied_questions(owner: tuple[int, int]) -> None:
    """The rules ask for different kinds of question."""
    fake = FakeLLM(_quiz_json(5))
    generate_quiz(*owner, 5, llm=fake)
    assert "Vary the kind of question" in fake.calls[0]["system"]
