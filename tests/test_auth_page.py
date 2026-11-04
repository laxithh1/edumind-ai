"""Tests for T-14: the real login and sign-up screen."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).parent.parent / "app.py")


def _start_app() -> AppTest:
    """Run app.py once and return the test handle."""
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    return at


def _button(at: AppTest, label: str):
    """Find a button by its label, in the main area or the sidebar."""
    return next(b for b in at.button if b.label == label)


def _sign_up(at: AppTest, first_name: str, email: str, password: str) -> None:
    """Fill in and submit the sign-up form."""
    at.text_input(key="signup_first_name").input(first_name)
    at.text_input(key="signup_email").input(email)
    at.text_input(key="signup_password").input(password)
    _button(at, "Create account").click().run()


def _log_in(at: AppTest, email: str, password: str) -> None:
    """Fill in and submit the login form."""
    at.text_input(key="login_email").input(email)
    at.text_input(key="login_password").input(password)
    _button(at, "Log in").click().run()


def _sidebar_says(at: AppTest, text: str) -> bool:
    """True if any sidebar text contains text."""
    return any(text in md.value for md in at.sidebar.markdown)


def test_sign_up_logs_in(tmp_data: Path) -> None:
    """Signing up as Sara shows 'Logged in as Sara' in the sidebar."""
    at = _start_app()
    _sign_up(at, "Sara", "sara@example.com", "password123")
    assert not at.exception
    assert _sidebar_says(at, "Logged in as Sara")


def test_short_password_shows_error(tmp_data: Path) -> None:
    """A 3 character password shows the minimum length error."""
    at = _start_app()
    _sign_up(at, "Sara", "sara@example.com", "abc")
    assert not at.exception
    assert "Password must be at least 8 characters." in [e.value for e in at.error]


def test_wrong_password_shows_error(tmp_data: Path) -> None:
    """After signing up and logging out, a wrong password is rejected."""
    at = _start_app()
    _sign_up(at, "Sara", "sara@example.com", "password123")
    _button(at, "Log out").click().run()
    _log_in(at, "sara@example.com", "wrong-password")
    assert not at.exception
    assert "Email or password is incorrect." in [e.value for e in at.error]


def test_right_password_logs_in(tmp_data: Path) -> None:
    """After signing up and logging out, the right password logs Sara back in."""
    at = _start_app()
    _sign_up(at, "Sara", "sara@example.com", "password123")
    _button(at, "Log out").click().run()
    _log_in(at, "sara@example.com", "password123")
    assert not at.exception
    assert _sidebar_says(at, "Logged in as Sara")
