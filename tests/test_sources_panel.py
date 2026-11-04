"""Tests for T-21: the Sources panel."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from edumind.auth.service import sign_up
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.rag import indexer
from edumind.ui.sources_panel import process_uploads

APP_PATH = str(Path(__file__).parent.parent / "app.py")


@pytest.fixture
def owner(tmp_data: Path) -> tuple[int, int]:
    """A user with a notebook. Returns (user id, notebook id)."""
    init_db()
    user = sign_up("Sara", "sara@example.com", "password123")
    return user["id"], create_notebook(user["id"], "Databases")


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


def _index(owner: tuple[int, int], fixtures_dir: Path, name: str) -> None:
    """Index one fixture PDF into the owner's notebook."""
    indexer.index_source(owner[0], owner[1], name, (fixtures_dir / name).read_bytes())


def test_process_uploads_statuses(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """sample.pdf and scanned.pdf come back as ready and no_text."""
    files = [(name, (fixtures_dir / name).read_bytes()) for name in ("sample.pdf", "scanned.pdf")]
    results = process_uploads(owner[0], owner[1], files)
    assert [result["status"] for result in results] == ["ready", "no_text"]


def test_ready_source_listed(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """An indexed sample.pdf shows its name, 12 pages and Ready."""
    _index(owner, fixtures_dir, "sample.pdf")
    at = _open_notebook()
    assert not at.exception
    assert any("sample.pdf" in md.value for md in at.markdown)
    assert any("12 pages" in c.value and "Ready" in c.value for c in at.caption)


def test_delete_source(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """'Delete' then 'Yes, remove' empties the list."""
    _index(owner, fixtures_dir, "sample.pdf")
    at = _open_notebook()
    _button(at, "Delete").click().run()
    _button(at, "Yes, remove").click().run()
    assert not at.exception
    assert any("No sources yet. Upload your course PDFs above." in c.value for c in at.caption)


def test_failed_source_shows_reason(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """A broken file shows why it failed."""
    _index(owner, fixtures_dir, "not_a_pdf.pdf")
    at = _open_notebook()
    assert any("Failed: This file isn't a valid PDF." in c.value for c in at.caption)
