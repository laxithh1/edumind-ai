"""Tests for T-07: user database functions."""

from pathlib import Path

import pytest

from edumind.db.connection import init_db
from edumind.db.users import create_user, get_user_by_email, get_user_by_id
from edumind.errors import EduMindError


def test_create_user_returns_int_id(tmp_data: Path) -> None:
    """create_user('Sara', 'sara@example.com', 'hash') returns an int id."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    assert isinstance(user_id, int)
    assert user_id > 0


def test_get_user_by_email_finds_user(tmp_data: Path) -> None:
    """get_user_by_email('  Sara@Example.COM ') finds that user."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    user = get_user_by_email("  Sara@Example.COM ")
    assert user is not None
    assert user["id"] == user_id
    assert user["first_name"] == "Sara"
    assert user["email"] == "sara@example.com"
    assert user["password_hash"] == "hash"
    assert "created_at" in user


def test_get_user_by_id_has_no_password_hash(tmp_data: Path) -> None:
    """get_user_by_id(id) has no 'password_hash' key."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    user = get_user_by_id(user_id)
    assert user is not None
    assert user["id"] == user_id
    assert user["first_name"] == "Sara"
    assert user["email"] == "sara@example.com"
    assert "password_hash" not in user


def test_duplicate_email_raises_error(tmp_data: Path) -> None:
    """Creating 'SARA@example.com' again raises EduMindError with exact message."""
    init_db()
    create_user("Sara", "sara@example.com", "hash")
    with pytest.raises(EduMindError) as exc_info:
        create_user("Sara", "SARA@example.com", "hash2")
    assert exc_info.value.user_message == "An account with this email already exists."
    assert exc_info.value.where == "users"


def test_get_user_by_email_nonexistent_returns_none(tmp_data: Path) -> None:
    """get_user_by_email('nobody@example.com') returns None."""
    init_db()
    user = get_user_by_email("nobody@example.com")
    assert user is None

