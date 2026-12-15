"""Tests for T-25: the Chat panel."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from edumind.auth.service import sign_up
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.errors import EduMindError
from edumind.models import Answer, Citation
from edumind.rag import answerer, indexer

APP_PATH = str(Path(__file__).parent.parent / "app.py")
QUESTION = "What uniquely identifies each row?"
ANSWER_TEXT = "A primary key uniquely identifies each row [1]."


@pytest.fixture
def owner(tmp_data: Path) -> tuple[int, int]:
    """A user with an empty notebook. Returns (user id, notebook id)."""
    init_db()
    user = sign_up("Sara", "sara@example.com", "password123")
    return user["id"], create_notebook(user["id"], "Databases")


@pytest.fixture
def indexed(owner: tuple[int, int], fixtures_dir: Path) -> tuple[int, int]:
    """The same notebook with sample.pdf indexed."""
    indexer.index_source(owner[0], owner[1], "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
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


def _fake_answer(*args: object, **kwargs: object) -> Answer:
    """A cited answer about primary keys."""
    return Answer(ANSWER_TEXT, [Citation(1, "sample.pdf", 5, "A primary key…")], True)


def _shows_conversation(at: AppTest) -> bool:
    """True if the question, the answer and the citation expander are all on screen."""
    texts = [md.value for md in at.markdown]
    labels = [expander.label for expander in at.expander]
    return QUESTION in texts and ANSWER_TEXT in texts and any("sample.pdf — page 5" in l for l in labels)


def test_no_ready_sources_message(owner: tuple[int, int]) -> None:
    """A notebook with no ready sources asks for a PDF."""
    at = _open_notebook()
    assert any("Upload a PDF to start asking questions." in box.value for box in at.info)


def test_question_and_cited_answer(indexed: tuple[int, int], monkeypatch: pytest.MonkeyPatch) -> None:
    """Asking shows the question, the answer and an expander for sample.pdf page 5."""
    monkeypatch.setattr(answerer, "answer_question", _fake_answer)
    at = _open_notebook()
    at.chat_input[0].set_value(QUESTION).run()
    assert not at.exception
    assert _shows_conversation(at)


def test_conversation_survives_new_session(indexed: tuple[int, int], monkeypatch: pytest.MonkeyPatch) -> None:
    """A fresh run (log in again, open the notebook) still shows both messages."""
    monkeypatch.setattr(answerer, "answer_question", _fake_answer)
    at = _open_notebook()
    at.chat_input[0].set_value(QUESTION).run()
    assert _shows_conversation(_open_notebook())


def test_not_found_in_info_box(indexed: tuple[int, int], monkeypatch: pytest.MonkeyPatch) -> None:
    """A not-found answer is shown in an info box."""
    monkeypatch.setattr(
        answerer, "answer_question", lambda *a, **k: Answer(answerer.NOT_FOUND_TEXT, [], False)
    )
    at = _open_notebook()
    at.chat_input[0].set_value("What is the capital of France?").run()
    assert any(answerer.NOT_FOUND_TEXT == box.value for box in at.info)


def test_error_is_shown(indexed: tuple[int, int], monkeypatch: pytest.MonkeyPatch) -> None:
    """An EduMindError from answering is shown and the app keeps working."""

    def fail(*args: object, **kwargs: object) -> Answer:
        raise EduMindError("Can't reach DeepSeek. Check your internet connection.", "llm")

    monkeypatch.setattr(answerer, "answer_question", fail)
    at = _open_notebook()
    at.chat_input[0].set_value(QUESTION).run()
    assert not at.exception
    assert any("Can't reach DeepSeek. Check your internet connection." in e.value for e in at.error)
