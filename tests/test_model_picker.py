"""Tests for the AI model picker: EduMind Flash calls deepseek-flash, EduMind Pro calls deepseek-v4-pro,
for the chat, summaries and quizzes alike."""

import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

from edumind import config
from edumind.auth.service import sign_up
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.rag import indexer, llm

APP_PATH = str(Path(__file__).parent.parent / "app.py")


def _quiz_json(count: int) -> str:
    """A valid quiz reply with count questions."""
    question = {"question": "What identifies a row?", "options": ["Primary key", "Index", "View", "Join"],
                "correct_index": 0, "explanation": "The primary key does.", "source": 1}
    return json.dumps({"questions": [dict(question, question=f"Question {i}?") for i in range(1, count + 1)]})


class RecordingClient:
    """Stands in for the DeepSeek client: records which model each request asked for, and for what."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []  # (what the call was for, model)
        self.messages = SimpleNamespace(create=self._create)

    @property
    def models(self) -> list[str]:
        """The model of every call, in order."""
        return [model for _, model in self.calls]

    def _create(self, **kwargs) -> SimpleNamespace:
        """Fake messages.create(): remember the model and reply like a chat, summary or quiz would."""
        system = kwargs["system"]
        if "multiple-choice" in system:
            kind, text = "quiz", _quiz_json(int(re.search(r"Create (\d+)", system).group(1)))
        elif "study summary" in system:
            kind, text = "summary", "# Keys\n## Primary keys\n- A primary key identifies rows (sample.pdf, p. 5)"
        else:
            kind, text = "chat", "A primary key uniquely identifies each row [1]."
        self.calls.append((kind, kwargs["model"]))
        return SimpleNamespace(
            stop_reason="end_turn",
            content=[SimpleNamespace(type="text", text=text)],
            usage=SimpleNamespace(input_tokens=10, output_tokens=5, cache_read_input_tokens=0),
        )


@pytest.fixture
def client(tmp_data: Path, fixtures_dir: Path, monkeypatch: pytest.MonkeyPatch) -> RecordingClient:
    """A user with sample.pdf indexed, and every AI call going to a RecordingClient."""
    init_db()
    user = sign_up("Sara", "sara@example.com", "password123")
    notebook_id = create_notebook(user["id"], "Databases")
    indexer.index_source(user["id"], notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    recorder = RecordingClient()
    monkeypatch.setattr(llm, "_get_client", lambda: recorder)
    return recorder


def _open_notebook() -> AppTest:
    """Log in and open the only notebook."""
    at = AppTest.from_file(APP_PATH, default_timeout=120)
    at.run()
    at.text_input(key="login_email").input("sara@example.com")
    at.text_input(key="login_password").input("password123")
    next(b for b in at.button if b.label == "Log in").click().run()
    next(b for b in at.button if b.label == "Open").click().run()
    return at


def _picker(at: AppTest):
    """The Flash / Pro picker in the notebook header."""
    return next(w for w in at.button_group if w.key.startswith("ai_model_"))


def _click(at: AppTest, label: str) -> None:
    """Click a button by its label."""
    next(b for b in at.button if b.label == label).click().run()
    assert not at.exception


def _ask(at: AppTest, question: str) -> None:
    """Type a question in the chat and send it."""
    at.chat_input[0].set_value(question).run()
    assert not at.exception


def test_names_map_to_deepseek_models() -> None:
    """The names students see and the DeepSeek models behind them."""
    assert config.AI_MODELS == {"EduMind Flash": "deepseek-flash", "EduMind Pro": "deepseek-v4-pro"}
    assert config.DEFAULT_AI_MODEL == "EduMind Flash"


def test_picker_shows_both_names_and_starts_on_flash(client: RecordingClient) -> None:
    """The picker offers EduMind Flash and EduMind Pro, and Flash is chosen at first."""
    picker = _picker(_open_notebook())
    assert list(picker.options) == ["EduMind Flash", "EduMind Pro"]
    assert picker.value == "EduMind Flash"


def test_switching_changes_the_model_deepseek_receives(client: RecordingClient) -> None:
    """Flash -> deepseek-flash, then Pro -> deepseek-v4-pro, then back to Flash -> deepseek-flash."""
    at = _open_notebook()
    _ask(at, "What is a primary key?")
    assert client.models == ["deepseek-flash"]

    _picker(at).set_value("EduMind Pro").run()
    _ask(at, "What uniquely identifies each row?")
    assert client.models == ["deepseek-flash", "deepseek-v4-pro"]

    _picker(at).set_value("EduMind Flash").run()
    _ask(at, "Explain primary keys again.")
    assert client.models == ["deepseek-flash", "deepseek-v4-pro", "deepseek-flash"]


def test_choice_stays_for_following_questions(client: RecordingClient) -> None:
    """After picking Pro, every next question uses Pro until the student switches back."""
    at = _open_notebook()
    _picker(at).set_value("EduMind Pro").run()
    _ask(at, "What is a primary key?")
    _ask(at, "And a foreign key?")
    assert client.models == ["deepseek-v4-pro", "deepseek-v4-pro"]
    assert _picker(at).value == "EduMind Pro"


def test_summary_uses_the_picked_model(client: RecordingClient) -> None:
    """A summary on Flash calls deepseek-flash; after switching to Pro it calls deepseek-v4-pro."""
    at = _open_notebook()
    _click(at, "Generate summary")
    _picker(at).set_value("EduMind Pro").run()
    _click(at, "Generate summary")
    assert client.calls == [("summary", "deepseek-flash"), ("summary", "deepseek-v4-pro")]


def test_quiz_uses_the_picked_model(client: RecordingClient) -> None:
    """A quiz on Pro calls deepseek-v4-pro."""
    at = _open_notebook()
    _picker(at).set_value("EduMind Pro").run()
    _click(at, "Generate quiz")
    assert client.calls == [("quiz", "deepseek-v4-pro")]
    assert len([r for r in at.radio if r.label.startswith("1. ")]) == 1  # the quiz really appeared


def test_one_choice_covers_chat_summary_and_quiz(client: RecordingClient) -> None:
    """Pick Pro once: the chat, a summary and a quiz all use deepseek-v4-pro. Back to Flash: all use Flash."""
    at = _open_notebook()
    _picker(at).set_value("EduMind Pro").run()
    _ask(at, "What is a primary key?")
    _click(at, "Generate summary")
    _click(at, "Generate quiz")
    assert client.calls == [("chat", "deepseek-v4-pro"), ("summary", "deepseek-v4-pro"), ("quiz", "deepseek-v4-pro")]

    client.calls.clear()
    _picker(at).set_value("EduMind Flash").run()
    _ask(at, "And a foreign key?")
    _click(at, "Generate summary")
    assert client.calls == [("chat", "deepseek-flash"), ("summary", "deepseek-flash")]


@pytest.mark.live
@pytest.mark.parametrize("name", ["EduMind Flash", "EduMind Pro"])
def test_live_deepseek_answers_with_the_picked_model(name: str) -> None:
    """Real call to DeepSeek: the reply says which model actually answered (costs a fraction of a cent)."""
    llm._get_client.cache_clear()
    model_id = config.AI_MODELS[name]
    response = llm._get_client().messages.create(
        model=model_id,
        max_tokens=50,
        messages=[{"role": "user", "content": "Reply with exactly the word OK."}],
    )
    assert response.model == model_id
