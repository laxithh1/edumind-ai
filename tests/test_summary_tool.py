"""Tests for T-29: the Summary tab."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from edumind.auth.service import sign_up
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.errors import EduMindError
from edumind.models import Answer, Citation
from edumind.rag import indexer, summarizer

APP_PATH = str(Path(__file__).parent.parent / "app.py")


@pytest.fixture
def owner(tmp_data: Path) -> tuple[int, int]:
    """A user with an empty notebook. Returns (user id, notebook id)."""
    init_db()
    user = sign_up("Sara", "sara@example.com", "password123")
    return user["id"], create_notebook(user["id"], "Databases")


@pytest.fixture
def indexed(owner: tuple[int, int], fixtures_dir: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    """sample.pdf indexed, and a fake summarizer."""
    indexer.index_source(owner[0], owner[1], "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    monkeypatch.setattr(
        summarizer,
        "summarize",
        lambda *a, **k: Answer(
            "## Key ideas\n- A primary key identifies rows (sample.pdf, p. 5)",
            [Citation(1, "sample.pdf", 5, "A primary key…")],
            True,
        ),
    )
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


def test_no_ready_sources(owner: tuple[int, int]) -> None:
    """A notebook with no ready sources asks for a PDF."""
    at = _open_notebook()
    assert any("Upload a PDF to create a summary." in box.value for box in at.info)


def test_generate_shows_summary(indexed: tuple[int, int]) -> None:
    """'Generate summary' shows the text and a citation expander."""
    at = _open_notebook()
    _button(at, "Generate summary").click().run()
    assert not at.exception
    assert any("Key ideas" in md.value for md in at.markdown)
    assert any("sample.pdf — page 5" in expander.label for expander in at.expander)


def test_previous_summaries(indexed: tuple[int, int]) -> None:
    """Generating twice shows 'Previous summaries' with 1 expander."""
    at = _open_notebook()
    _button(at, "Generate summary").click().run()
    _button(at, "Generate summary").click().run()
    assert not at.exception
    assert any("Previous summaries" in md.value for md in at.markdown)
    assert len([expander for expander in at.expander if "All sources" in expander.label]) == 1


def test_error_is_shown(indexed: tuple[int, int], monkeypatch: pytest.MonkeyPatch) -> None:
    """An EduMindError from the summarizer is shown."""

    def fail(*args: object, **kwargs: object) -> Answer:
        raise EduMindError("Upload at least one ready source first.", "summarizer")

    monkeypatch.setattr(summarizer, "summarize", fail)
    at = _open_notebook()
    _button(at, "Generate summary").click().run()
    assert not at.exception
    assert any("Upload at least one ready source first." in e.value for e in at.error)


def test_clear_summaries(indexed: tuple[int, int]) -> None:
    """'Clear summaries' then 'Yes, clear' removes the summary and the button."""
    at = _open_notebook()
    _button(at, "Generate summary").click().run()
    _button(at, "Clear summaries").click().run()
    assert any("Clear all summaries in this notebook? This can't be undone." in w.value for w in at.warning)
    _button(at, "Yes, clear").click().run()
    assert not at.exception
    assert not any("Key ideas" in md.value for md in at.markdown)
    assert "Clear summaries" not in [b.label for b in at.button]


def test_cancel_keeps_summaries(indexed: tuple[int, int]) -> None:
    """'Clear summaries' then 'Cancel' keeps the summary."""
    at = _open_notebook()
    _button(at, "Generate summary").click().run()
    _button(at, "Clear summaries").click().run()
    _button(at, "Cancel").click().run()
    assert not at.exception
    assert any("Key ideas" in md.value for md in at.markdown)


def test_download_button_appears_after_summary(indexed: tuple[int, int]) -> None:
    """No Download PDF button before a summary exists; one after 'Generate summary'."""
    at = _open_notebook()
    assert not [b for b in at.download_button if b.label == "Download PDF"]
    _button(at, "Generate summary").click().run()
    assert not at.exception
    assert len([b for b in at.download_button if b.label == "Download PDF"]) == 1


def test_each_previous_summary_has_a_download(indexed: tuple[int, int]) -> None:
    """With two summaries, the newest and the older one each get a Download PDF button."""
    at = _open_notebook()
    _button(at, "Generate summary").click().run()
    _button(at, "Generate summary").click().run()
    assert len([b for b in at.download_button if b.label == "Download PDF"]) == 2


def test_length_explains_purpose(indexed: tuple[int, int]) -> None:
    """The length choice says what each summary is for."""
    at = _open_notebook()
    assert any("For a quick review before an exam." in c.value for c in at.caption)
    at.button_group(key=f"summary_length_{indexed[1]}").set_value("Detailed").run()
    assert any("For learning the topic." in c.value for c in at.caption)


def test_pdf_file_name() -> None:
    """The file name uses the notebook name (safe characters only) and the length."""
    from edumind.ui.summary_tool import _pdf_file_name

    assert _pdf_file_name("Databases", {"length": "short"}) == "Databases_short_summary.pdf"
    assert _pdf_file_name("Algoritma / Analizi?", {"length": "detailed"}) == "Algoritma___Analizi_detailed_summary.pdf"
