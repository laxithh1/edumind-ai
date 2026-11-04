"""Tests for T-20: the notebook three-panel layout."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from edumind.ui import chat_panel

APP_PATH = str(Path(__file__).parent.parent / "app.py")


def _button(at: AppTest, label: str):
    """Find a button by its label, in the main area or the sidebar."""
    return next(b for b in at.button if b.label == label)


def _open_databases() -> AppTest:
    """Sign up, create the notebook 'Databases' and open it."""
    at = AppTest.from_file(APP_PATH, default_timeout=120)
    at.run()
    at.text_input(key="signup_first_name").input("Sara")
    at.text_input(key="signup_email").input("sara@example.com")
    at.text_input(key="signup_password").input("password123")
    _button(at, "Create account").click().run()
    at.text_input(key="new_notebook_name").input("Databases")
    _button(at, "Create").click().run()
    _button(at, "Open").click().run()
    return at


def test_title_and_subheaders(tmp_data: Path) -> None:
    """The page shows the notebook title and the three panel subheaders."""
    at = _open_databases()
    assert not at.exception
    assert "Databases" in [title.value for title in at.title]
    assert {"Sources", "Chat", "Study tools"} <= {sub.value for sub in at.subheader}


def test_tabs_exist(tmp_data: Path) -> None:
    """Tabs 'Summary' and 'Quiz' exist."""
    at = _open_databases()
    assert [tab.label for tab in at.tabs] == ["Summary", "Quiz"]


def test_crash_in_one_panel_is_contained(tmp_data: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A crash in the chat panel leaves the page up with a friendly error."""

    def boom(user: dict, notebook_id: int) -> None:
        raise RuntimeError("boom")

    monkeypatch.setattr(chat_panel, "render_chat_panel", boom)
    at = _open_databases()
    assert not at.exception
    assert "Sources" in [sub.value for sub in at.subheader]
    assert any("Something went wrong in Chat" in e.value for e in at.error)


def test_back_to_notebooks(tmp_data: Path) -> None:
    """'← All notebooks' returns to the notebooks list."""
    at = _open_databases()
    _button(at, "← All notebooks").click().run()
    assert "Your notebooks" in [sub.value for sub in at.subheader]
