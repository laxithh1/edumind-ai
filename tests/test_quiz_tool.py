"""Tests for T-30: the Quiz tab."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from edumind.auth.service import sign_up
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.models import Citation, QuizQuestion
from edumind.rag import indexer, quiz_generator

APP_PATH = str(Path(__file__).parent.parent / "app.py")


@pytest.fixture
def owner(tmp_data: Path) -> tuple[int, int]:
    """A user with an empty notebook. Returns (user id, notebook id)."""
    init_db()
    user = sign_up("Sara", "sara@example.com", "password123")
    return user["id"], create_notebook(user["id"], "Databases")


@pytest.fixture
def indexed(owner: tuple[int, int], fixtures_dir: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    """sample.pdf indexed, and a fake quiz generator with 5 fixed questions."""
    indexer.index_source(owner[0], owner[1], "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    citation = Citation(1, "sample.pdf", 5, "A primary key…")
    questions = [
        QuizQuestion(f"Question {i}?", ["Right", "Wrong A", "Wrong B", "Wrong C"], 0, "Because.", citation)
        for i in range(1, 6)
    ]
    monkeypatch.setattr(quiz_generator, "generate_quiz", lambda *a, **k: questions)
    return owner


def _button(at: AppTest, label: str):
    """Find a button by its label, in the main area or the sidebar."""
    return next(b for b in at.button if b.label == label)


def _open_notebook() -> AppTest:
    """Log in and open the only notebook."""
    at = AppTest.from_file(APP_PATH, default_timeout=120)
    at.run()
    at.text_input(key="login_email").input("sara@example.com")
    at.text_input(key="login_password").input("password123")
    _button(at, "Log in").click().run()
    _button(at, "Open").click().run()
    return at


def _question_radios(at: AppTest) -> list:
    """The radio groups of the active quiz's questions."""
    return [radio for radio in at.radio if radio.label[0].isdigit()]


def _answer_and_submit(at: AppTest) -> None:
    """Generate a quiz, answer 3 right and 2 wrong, and submit."""
    _button(at, "Generate quiz").click().run()
    for i, radio in enumerate(_question_radios(at)):
        radio.set_value(0 if i < 3 else 1)
    at.run()
    _button(at, "Submit answers").click().run()


def test_no_ready_sources(owner: tuple[int, int]) -> None:
    """A notebook with no ready sources asks for a PDF."""
    at = _open_notebook()
    assert any("Upload a PDF to create a quiz." in box.value for box in at.info)


def test_generate_shows_questions(indexed: tuple[int, int]) -> None:
    """'Generate quiz' shows 5 radio groups."""
    at = _open_notebook()
    _button(at, "Generate quiz").click().run()
    assert not at.exception
    assert len(_question_radios(at)) == 5


def test_submit_shows_score(indexed: tuple[int, int]) -> None:
    """3 right and 2 wrong shows 3/5, 'Correct' and 'Wrong — correct answer:'."""
    at = _open_notebook()
    _answer_and_submit(at)
    assert not at.exception
    assert at.metric[0].value == "3/5"
    texts = [md.value for md in at.markdown]
    assert any("Correct" in text for text in texts)
    assert any("Wrong — correct answer:" in text for text in texts)


def test_past_scores(indexed: tuple[int, int]) -> None:
    """After submitting, 'Past scores' has a row with 3 out of 5."""
    at = _open_notebook()
    _answer_and_submit(at)
    assert any("Past scores" in md.value for md in at.markdown)
    assert at.dataframe[0].value["Score"].tolist() == ["3/5"]


def test_new_quiz(indexed: tuple[int, int]) -> None:
    """'New quiz' brings back the 'Generate quiz' button."""
    at = _open_notebook()
    _answer_and_submit(at)
    _button(at, "New quiz").click().run()
    assert not at.exception
    assert "Generate quiz" in [b.label for b in at.button]


def test_no_clear_button_without_quizzes(indexed: tuple[int, int]) -> None:
    """A notebook with no quizzes has nothing to clear."""
    at = _open_notebook()
    assert "Clear quizzes" not in [b.label for b in at.button]


def test_clear_quizzes_after_result(indexed: tuple[int, int]) -> None:
    """Clearing from the result screen removes the scores and goes back to the start."""
    at = _open_notebook()
    _answer_and_submit(at)
    _button(at, "Clear quizzes").click().run()
    assert any("Clear all quizzes and scores in this notebook? This can't be undone." in w.value for w in at.warning)
    _button(at, "Yes, clear").click().run()
    assert not at.exception
    labels = [b.label for b in at.button]
    assert "Generate quiz" in labels and "Clear quizzes" not in labels
    assert not any("Past scores" in md.value for md in at.markdown)


def test_clear_quizzes_while_answering(indexed: tuple[int, int]) -> None:
    """Clearing a quiz that is still on screen doesn't leave a broken screen behind."""
    at = _open_notebook()
    _button(at, "Generate quiz").click().run()
    _button(at, "Clear quizzes").click().run()
    _button(at, "Yes, clear").click().run()
    assert not at.exception
    assert not at.error
    assert "Generate quiz" in [b.label for b in at.button]


def test_cancel_keeps_quizzes(indexed: tuple[int, int]) -> None:
    """'Clear quizzes' then 'Cancel' keeps the score."""
    at = _open_notebook()
    _answer_and_submit(at)
    _button(at, "Clear quizzes").click().run()
    _button(at, "Cancel").click().run()
    assert not at.exception
    assert at.metric[0].value == "3/5"
    assert at.dataframe[0].value["Score"].tolist() == ["3/5"]


def _downloads(at: AppTest) -> list:
    """The quiz's Download PDF buttons on screen."""
    return [b for b in at.download_button if b.label == "Download quiz as PDF"]


def test_quiz_download_shows_with_a_quiz(indexed: tuple[int, int]) -> None:
    """No quiz download before a quiz exists; one while answering and one on the results screen."""
    at = _open_notebook()
    assert not _downloads(at)
    _button(at, "Generate quiz").click().run()
    assert len(_downloads(at)) == 1
    for radio in _question_radios(at):
        radio.set_value(0)
    at.run()
    _button(at, "Submit answers").click().run()
    assert not at.exception
    assert len(_downloads(at)) == 1


def test_quiz_file_name() -> None:
    """The file name uses the notebook name (safe characters only) and the number of questions."""
    from edumind.ui.quiz_tool import _quiz_file_name

    assert _quiz_file_name("Databases", {"questions": [1, 2, 3, 4, 5]}) == "Databases_quiz_5_questions.pdf"
