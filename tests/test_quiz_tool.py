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


def _saved_lines(at: AppTest) -> list[str]:
    """Each row of the 'Your quizzes' table as 'Last 3/5 · best 3/5 · 1 try' (or 'Not taken yet')."""
    table = next(df for df in at.dataframe if df.key == "quiz_table_" + str(_notebook_id(at)))
    lines = []
    for row in table.value.to_dict("records"):
        if row["Tries"] == 0:
            lines.append("Not taken yet")
        else:
            tries = "1 try" if row["Tries"] == 1 else f"{row['Tries']} tries"
            lines.append(f"Last {row['Last']} · best {row['Best']} · {tries}")
    return lines


def _notebook_id(at: AppTest) -> int:
    """The open notebook's id, read from the quiz table's key."""
    key = next(df.key for df in at.dataframe if df.key and df.key.startswith("quiz_table_"))
    return int(key.removeprefix("quiz_table_"))


def _select_quiz(at: AppTest, row: int) -> None:
    """Click one row of the 'Your quizzes' table, like the student does."""
    at.session_state[f"quiz_table_{_notebook_id(at)}"] = {"selection": {"rows": [row], "columns": [], "cells": []}}
    at.run()


def test_past_scores(indexed: tuple[int, int]) -> None:
    """After submitting and going back, 'Your quizzes' lists the quiz with its 3 out of 5."""
    at = _open_notebook()
    _answer_and_submit(at)
    _button(at, "New quiz").click().run()
    assert any("Your quizzes" in md.value for md in at.markdown)
    assert _saved_lines(at) == ["Last 3/5 · best 3/5 · 1 try"]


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
    assert not any("Your quizzes" in md.value for md in at.markdown)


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
    _button(at, "New quiz").click().run()
    assert _saved_lines(at) == ["Last 3/5 · best 3/5 · 1 try"]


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


def test_unfinished_quiz_is_listed_and_can_be_taken(indexed: tuple[int, int]) -> None:
    """Leaving a quiz before submitting keeps it as 'Not taken yet', with 'Take quiz' and no review."""
    at = _open_notebook()
    _button(at, "Generate quiz").click().run()
    _button(at, "Back to quizzes").click().run()
    assert _saved_lines(at) == ["Not taken yet"]
    assert "Review" not in [b.label for b in at.button]  # nothing to do until a row is clicked
    _select_quiz(at, 0)
    assert next(b for b in at.button if b.label == "Review").disabled
    _button(at, "Take quiz").click().run()
    assert len(_question_radios(at)) == 5


def test_retake_starts_with_empty_answers_and_adds_a_try(indexed: tuple[int, int]) -> None:
    """'Retake' shows the same questions with nothing picked; a better try updates last and best."""
    at = _open_notebook()
    _answer_and_submit(at)  # 3/5
    _button(at, "New quiz").click().run()
    _select_quiz(at, 0)
    _button(at, "Retake").click().run()
    radios = _question_radios(at)
    assert [r.label for r in radios] == [f"{i}. Question {i}?" for i in range(1, 6)]
    assert all(r.value is None for r in radios)
    for radio in radios:
        radio.set_value(0)
    at.run()
    _button(at, "Submit answers").click().run()
    assert at.metric[0].value == "5/5"
    _button(at, "New quiz").click().run()
    assert _saved_lines(at) == ["Last 5/5 · best 5/5 · 2 tries"]


def test_review_shows_the_last_try_with_your_wrong_answers(indexed: tuple[int, int]) -> None:
    """'Review' reopens the last try: the score, which were right, and what was picked when wrong."""
    at = _open_notebook()
    _answer_and_submit(at)  # questions 4 and 5 answered "Wrong A"
    _button(at, "New quiz").click().run()
    _select_quiz(at, 0)
    _button(at, "Review").click().run()
    assert not at.exception
    assert at.metric[0].value == "3/5"
    texts = [md.value for md in at.markdown]
    assert sum("Correct" in t for t in texts) == 3
    assert [c.value for c in at.caption if c.value.startswith("Your answer")] == ["Your answer: Wrong A"] * 2


def test_retake_from_the_result_screen(indexed: tuple[int, int]) -> None:
    """'Retake this quiz' on the result screen starts the same quiz again."""
    at = _open_notebook()
    _answer_and_submit(at)
    _button(at, "Retake this quiz").click().run()
    assert len(_question_radios(at)) == 5
    assert all(r.value is None for r in _question_radios(at))


def test_each_quiz_is_listed_newest_first(indexed: tuple[int, int]) -> None:
    """Two quizzes give two entries in 'Your quizzes'."""
    at = _open_notebook()
    _answer_and_submit(at)
    _button(at, "New quiz").click().run()
    _button(at, "Generate quiz").click().run()
    _button(at, "Back to quizzes").click().run()
    assert _saved_lines(at) == ["Not taken yet", "Last 3/5 · best 3/5 · 1 try"]
