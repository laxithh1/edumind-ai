"""Tests for the redesign: top bar pages, settings rules and the home page numbers."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from edumind.auth.service import change_first_name, change_password, delete_account, log_in, sign_up
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.study import get_study_stats
from edumind.db.users import get_user_by_email
from edumind.errors import EduMindError

APP_PATH = str(Path(__file__).parent.parent / "app.py")


def _user() -> dict:
    """Create the tables and the account Sara / sara@example.com."""
    init_db()
    return sign_up("Sara", "sara@example.com", "password123")


def test_change_first_name(tmp_data: Path) -> None:
    """A new first name is saved and returned."""
    user = change_first_name(_user(), "  Sara Nur ")
    assert user["first_name"] == "Sara Nur"
    assert log_in("sara@example.com", "password123")["first_name"] == "Sara Nur"


def test_change_first_name_blank(tmp_data: Path) -> None:
    """A blank name is refused."""
    with pytest.raises(EduMindError, match="Please enter your first name."):
        change_first_name(_user(), "   ")


def test_change_password(tmp_data: Path) -> None:
    """After a change only the new password logs in."""
    user = _user()
    change_password(user, "password123", "newpassword1", "newpassword1")
    assert log_in("sara@example.com", "newpassword1")["id"] == user["id"]
    with pytest.raises(EduMindError):
        log_in("sara@example.com", "password123")


@pytest.mark.parametrize(
    ("current", "new", "confirm", "message"),
    [
        ("wrong-pass", "newpassword1", "newpassword1", "Your current password is incorrect."),
        ("password123", "short", "short", "Password must be at least 8 characters."),
        ("password123", "newpassword1", "different1", "The new passwords don't match."),
    ],
)
def test_change_password_errors(tmp_data: Path, current: str, new: str, confirm: str, message: str) -> None:
    """Wrong current password, a short one and a mismatch are each refused."""
    with pytest.raises(EduMindError, match=message):
        change_password(_user(), current, new, confirm)


def test_delete_account(tmp_data: Path) -> None:
    """The right password deletes the user and their notebooks."""
    user = _user()
    create_notebook(user["id"], "Databases")
    delete_account(user, "password123")
    assert get_user_by_email("sara@example.com") is None


def test_delete_account_wrong_password(tmp_data: Path) -> None:
    """A wrong password keeps the account."""
    user = _user()
    with pytest.raises(EduMindError, match="Password is incorrect"):
        delete_account(user, "wrong-pass")
    assert get_user_by_email("sara@example.com") is not None


def test_study_stats_new_user(tmp_data: Path) -> None:
    """A new user with one notebook has zeros and no average yet."""
    user = _user()
    create_notebook(user["id"], "Databases")
    assert get_study_stats(user["id"]) == {
        "notebooks": 1, "sources": 0, "questions": 0, "quizzes": 0, "average_score": None,
    }


def _signed_up_app() -> AppTest:
    """Run the app and sign up as Sara."""
    at = AppTest.from_file(APP_PATH, default_timeout=60)
    at.run()
    at.text_input(key="signup_first_name").input("Sara")
    at.text_input(key="signup_email").input("sara@example.com")
    at.text_input(key="signup_password").input("password123")
    next(b for b in at.button if b.label == "Create account").click().run()
    return at


def test_top_bar_opens_help_and_settings(tmp_data: Path) -> None:
    """Help in the top bar and Settings in the profile menu open their pages."""
    at = _signed_up_app()
    assert any("Good" in c.value and "Sara" in c.value for c in at.caption)
    at.button(key="nav_help_off").click().run()
    assert not at.exception
    assert any(t.value == "Help & FAQ" for t in at.title)
    at.button(key="menu_settings").click().run()
    assert not at.exception
    assert any(t.value == "Settings" for t in at.title)


def test_google_first_visit_creates_account(tmp_data: Path) -> None:
    """A verified Google email with no account gets one, named after the first name."""
    init_db()
    from edumind.auth.service import sign_in_with_google

    user = sign_in_with_google("Ali.Kaya@Gmail.com", "Ali Kaya", True)
    assert user["first_name"] == "Ali"
    assert user["email"] == "ali.kaya@gmail.com"
    assert sign_in_with_google("ali.kaya@gmail.com", "Ali Kaya", True)["id"] == user["id"]


def test_google_uses_existing_account(tmp_data: Path) -> None:
    """Google sign-in with the email of a password account logs in to that same account."""
    user = _user()
    from edumind.auth.service import sign_in_with_google

    assert sign_in_with_google("sara@example.com", "Sara Y", True)["id"] == user["id"]


def test_google_unverified_email_refused(tmp_data: Path) -> None:
    """An email Google hasn't verified is refused."""
    init_db()
    from edumind.auth.service import sign_in_with_google

    with pytest.raises(EduMindError, match="hasn't verified"):
        sign_in_with_google("x@gmail.com", "X", False)
