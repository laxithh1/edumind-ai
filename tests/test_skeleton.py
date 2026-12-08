"""Tests for T-02: settings, errors, the fake LLM and the temporary data folder."""

from pathlib import Path

import pytest

from edumind import config
from edumind.errors import EduMindError, NoTextError
from tests.fakes import FakeLLM


def test_config_values() -> None:
    """Core settings have the values the task fixes."""
    assert config.CHUNK_SIZE == 800
    assert config.EMBEDDING_DIM == 384
    assert config.TOP_K == 5


def test_llm_model_default_and_override(monkeypatch: pytest.MonkeyPatch) -> None:
    """llm_model() defaults to deepseek-flash and follows EDUMIND_MODEL."""
    monkeypatch.delenv("EDUMIND_MODEL", raising=False)
    assert config.llm_model() == "deepseek-flash"
    monkeypatch.setenv("EDUMIND_MODEL", "deepseek-v4-pro")
    assert config.llm_model() == "deepseek-v4-pro"


def test_edumind_error_prints_and_keeps_message(capsys: pytest.CaptureFixture) -> None:
    """Creating an EduMindError prints the error line and keeps user_message."""
    error = EduMindError("hello", "test")
    captured = capsys.readouterr()
    assert "[EduMind ERROR] test: hello" in captured.err
    assert error.user_message == "hello"


def test_no_text_error_is_edumind_error() -> None:
    """NoTextError is a kind of EduMindError."""
    assert issubclass(NoTextError, EduMindError)


def test_fake_llm_scripted_replies() -> None:
    """FakeLLM returns replies in order, repeats the last one, and records calls."""
    fake = FakeLLM(["one", "two"])
    replies = [fake("sys", [{"role": "user", "content": "hi"}]).text for _ in range(3)]
    assert replies == ["one", "two", "two"]
    assert len(fake.calls) == 3


def test_tmp_data_creates_folders(tmp_data: Path) -> None:
    """The tmp_data fixture creates uploads and indexes inside the temporary path."""
    assert (tmp_data / "uploads").is_dir()
    assert (tmp_data / "indexes").is_dir()
    assert config.data_dir() == tmp_data
