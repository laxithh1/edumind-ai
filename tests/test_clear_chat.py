"""Tests for T-33: the Clear chat button."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from edumind.auth.service import sign_up
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.models import Answer
from edumind.rag import answerer, indexer

APP_PATH = str(Path(__file__).parent.parent / "app.py")
QUESTION = "What uniquely identifies each row?"
ANSWER_TEXT = "A primary key uniquely identifies each row."


@pytest.fixture
def asked(tmp_data: Path, fixtures_dir: Path, monkeypatch: pytest.MonkeyPatch) -> AppTest:
    """A logged-in student with sample.pdf indexed who has already asked one question."""
    init_db()
    user = sign_up("Sara", "sara@example.com", "password123")
    notebook_id = create_notebook(user["id"], "Databases")
    indexer.index_source(user["id"], notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    monkeypatch.setattr(answerer, "answer_question", lambda *a, **k: Answer(ANSWER_TEXT, [], True))
    at = AppTest.from_file(APP_PATH, default_timeout=120)
    at.run()
    at.text_input(key="login_email").input("sara@example.com")
    at.text_input(key="login_password").input("password123")
    _button(at, "Log in").click().run()
    _button(at, "Open").click().run()
    at.chat_input[0].set_value(QUESTION).run()
    return at


def _button(at: AppTest, label: str):
    """Find a button by its label."""
    return next(b for b in at.button if b.label == label)


def test_clear_empties_the_chat(asked: AppTest) -> None:
    """'Clear chat' then 'Yes, clear' brings the empty-chat caption back."""
    _button(asked, "Clear chat").click().run()
    assert any("Clear all messages in this notebook? This can't be undone." in w.value for w in asked.warning)
    _button(asked, "Yes, clear").click().run()
    assert not asked.exception
    assert any("Ask anything about your files" in caption.value for caption in asked.caption)
    assert ANSWER_TEXT not in [md.value for md in asked.markdown]


def test_cancel_keeps_the_messages(asked: AppTest) -> None:
    """'Clear chat' then 'Cancel' keeps the messages and hides the warning."""
    _button(asked, "Clear chat").click().run()
    _button(asked, "Cancel").click().run()
    assert not asked.exception
    assert not asked.warning
    texts = [md.value for md in asked.markdown]
    assert QUESTION in texts and ANSWER_TEXT in texts
