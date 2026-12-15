"""Tests for the redesign: tick boxes choose which sources the answers use."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from edumind.auth.service import sign_up
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.sources import list_sources
from edumind.rag import indexer
from edumind.ui.session import PREFIX

APP_PATH = str(Path(__file__).parent.parent / "app.py")


@pytest.fixture
def two_sources(tmp_data: Path, fixtures_dir: Path) -> tuple[int, int]:
    """Sara's notebook with sample.pdf and second.pdf indexed. Returns (user id, notebook id)."""
    init_db()
    user = sign_up("Sara", "sara@example.com", "password123")
    notebook_id = create_notebook(user["id"], "Databases")
    for name in ("sample.pdf", "second.pdf"):
        indexer.index_source(user["id"], notebook_id, name, (fixtures_dir / name).read_bytes())
    return user["id"], notebook_id


def _open_notebook() -> AppTest:
    """Log in and open the only notebook."""
    at = AppTest.from_file(APP_PATH, default_timeout=120)
    at.run()
    at.text_input(key="login_email").input("sara@example.com")
    at.text_input(key="login_password").input("password123")
    next(b for b in at.button if b.label == "Log in").click().run()
    next(b for b in at.button if b.label == "Open").click().run()
    return at


def _selected(at: AppTest, notebook_id: int):
    """The source ids the answers will use (None = all)."""
    return at.session_state[f"{PREFIX}selected_sources_{notebook_id}"]


def test_all_ticked_means_all_sources(two_sources: tuple[int, int]) -> None:
    """Both sources start ticked, which means 'use all'."""
    at = _open_notebook()
    assert not at.exception
    assert _selected(at, two_sources[1]) is None
    assert any("Answers only use the ticked sources." in c.value for c in at.caption)


def test_untick_one_source(two_sources: tuple[int, int]) -> None:
    """Unticking second.pdf leaves only sample.pdf selected."""
    user_id, notebook_id = two_sources
    ids = {s["file_name"]: s["id"] for s in list_sources(user_id, notebook_id)}
    at = _open_notebook()
    at.checkbox(key=f"use_source_{ids['second.pdf']}").uncheck().run()
    assert not at.exception
    assert _selected(at, notebook_id) == [ids["sample.pdf"]]
