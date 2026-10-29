"""Tests for T-06: password hashing and verification with bcrypt."""

import pytest

from edumind.auth.passwords import hash_password, verify_password


def test_hash_password_format() -> None:
    """hash_password('secret123') is not 'secret123' and starts with '$2'."""
    hashed = hash_password("secret123")
    assert hashed != "secret123"
    assert hashed.startswith("$2")


def test_verify_password_correct() -> None:
    """verify_password('secret123', that hash) is True."""
    hashed = hash_password("secret123")
    assert verify_password("secret123", hashed) is True


def test_verify_password_wrong() -> None:
    """verify_password('wrong-pass', that hash) is False."""
    hashed = hash_password("secret123")
    assert verify_password("wrong-pass", hashed) is False


def test_hash_password_salting() -> None:
    """Hashing 'secret123' twice gives two different hashes (salting)."""
    hash1 = hash_password("secret123")
    hash2 = hash_password("secret123")
    assert hash1 != hash2


def test_verify_password_invalid_hash(capsys: pytest.CaptureFixture[str]) -> None:
    """verify_password('secret123', 'not-a-hash') returns False and prints error line."""
    result = verify_password("secret123", "not-a-hash")
    assert result is False
    captured = capsys.readouterr()
    assert "[EduMind ERROR] passwords: Stored password hash is invalid." in captured.err

