"""Tests for T-19: the notebooks screen."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).parent.parent / "app.py")


def _button(at: AppTest, label: str):
    """Find a button by its label, in the main area or the sidebar."""
    return next(b for b in at.button if b.label == label)


def _start_signed_up() -> AppTest:
    """Run app.py and sign up a new student."""
    at = AppTest.from_file(APP_PATH, default_timeout=120)
    at.run()
    at.text_input(key="signup_first_name").input("Sara")
    at.text_input(key="signup_email").input("sara@example.com")
    at.text_input(key="signup_password").input("password123")
    _button(at, "Create account").click().run()
    return at


def _create(at: AppTest, name: str) -> None:
    """Fill in and submit the new notebook form."""
    at.text_input(key="new_notebook_name").input(name)
    _button(at, "Create").click().run()


def test_new_user_sees_empty_message(tmp_data: Path) -> None:
    """A new user sees the 'No notebooks yet' message."""
    at = _start_signed_up()
    assert not at.exception
    assert any("No notebooks yet" in box.value for box in at.info)


def test_create_notebook_shows_card(tmp_data: Path) -> None:
    """Creating 'Databases' shows a card with '0 sources'."""
    at = _start_signed_up()
    _create(at, "Databases")
    assert not at.exception
    assert any("Databases" in md.value for md in at.markdown)
    assert any("0 sources" in caption.value for caption in at.caption)


def test_blank_name_shows_error(tmp_data: Path) -> None:
    """A blank name shows the length message."""
    at = _start_signed_up()
    _create(at, "")
    assert any("Notebook name must be 1 to 60 characters." in e.value for e in at.error)


def test_open_shows_notebook_view(tmp_data: Path) -> None:
    """Clicking 'Open' shows the notebook view."""
    at = _start_signed_up()
    _create(at, "Databases")
    _button(at, "Open").click().run()
    assert not at.exception
    assert "← All notebooks" in [b.label for b in at.button]


def test_delete_removes_card(tmp_data: Path) -> None:
    """'Delete' then 'Yes, delete' removes the card and the empty message returns."""
    at = _start_signed_up()
    _create(at, "Databases")
    _button(at, "Delete").click().run()
    _button(at, "Yes, delete").click().run()
    assert not at.exception
    assert any("No notebooks yet" in box.value for box in at.info)
