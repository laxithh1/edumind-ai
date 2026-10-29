"""Tests for T-13: the app frame, login state and safe sections."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).parent.parent / "app.py")
LOG_IN_BUTTON = "Log in"


def _button(at: AppTest, label: str):
    """Find a button by its label, in the main area or the sidebar."""
    return next(b for b in at.button if b.label == label)


def _start_app() -> AppTest:
    """Run app.py once and return the test handle."""
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    return at


def _sign_up_test_user(at: AppTest) -> None:
    """Create the account Test / test@example.com through the sign-up form."""
    at.text_input(key="signup_first_name").input("Test")
    at.text_input(key="signup_email").input("test@example.com")
    at.text_input(key="signup_password").input("password123")
    _button(at, "Create account").click().run()


def test_app_runs_and_shows_login(tmp_data: Path) -> None:
    """app.py runs without an exception and shows the login button."""
    at = _start_app()
    assert not at.exception
    assert LOG_IN_BUTTON in [b.label for b in at.button]


def test_test_user_login_shows_sidebar_name(tmp_data: Path) -> None:
    """Signing up as Test shows 'Logged in as Test' in the sidebar."""
    at = _start_app()
    _sign_up_test_user(at)
    assert not at.exception
    assert any("Logged in as Test" in md.value for md in at.sidebar.markdown)


def test_log_out_returns_to_login(tmp_data: Path) -> None:
    """Clicking 'Log out' returns to the login screen."""
    at = _start_app()
    _sign_up_test_user(at)
    _button(at, "Log out").click().run()
    assert not at.exception
    assert LOG_IN_BUTTON in [b.label for b in at.button]


def test_safe_render_shows_edumind_error(tmp_data: Path) -> None:
    """safe_render shows an EduMindError's message as an error box."""

    def app() -> None:
        from edumind.errors import EduMindError
        from edumind.ui.safe import safe_render

        def boom() -> None:
            raise EduMindError("Boom message", "t")

        safe_render("Test", boom)

    at = AppTest.from_function(app)
    at.run()
    assert not at.exception
    assert any("Boom message" in e.value for e in at.error)
