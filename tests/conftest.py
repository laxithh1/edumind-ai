"""Shared test setup: a temporary data folder and the fixtures folder."""

from pathlib import Path

import pytest

from edumind import config


@pytest.fixture
def tmp_data(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
    """Point EDUMIND_DATA_DIR at a temporary folder so tests never touch the real data/."""
    data_path = tmp_path / "data"
    monkeypatch.setenv("EDUMIND_DATA_DIR", str(data_path))
    monkeypatch.delenv("EDUMIND_DEMO_MODE", raising=False)  # a local .env must not change test results
    config.ensure_dirs()
    return data_path


@pytest.fixture
def fixtures_dir() -> Path:
    """Path to tests/fixtures, where the test PDFs live."""
    return Path(__file__).parent / "fixtures"
