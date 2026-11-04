"""Tests for T-35: look and feel."""

import tomllib
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).parent.parent


def test_theme_color() -> None:
    """.streamlit/config.toml parses and primaryColor is the presentation's blue."""
    settings = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    assert settings["theme"]["primaryColor"] == "#3A4CC9"


def test_app_runs(tmp_data: Path) -> None:
    """AppTest of app.py runs with no exception."""
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=120)
    at.run()
    assert not at.exception
