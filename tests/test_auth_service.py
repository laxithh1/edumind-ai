"""Tests for T-08: sign-up and login rules."""

from pathlib import Path

import pytest

from edumind.auth.service import log_in, sign_up
from edumind.db.connection import init_db
from edumind.errors import EduMindError


def test_sign_up_success(tmp_data: Path) -> None:
    """sign_up with valid data returns first_name, email, int id, and no password_hash."""
    init_db()
    user = sign_up("Sara", "  Sara@Example.com ", "password123")
    assert user["first_name"] == "Sara"
    assert user["email"] == "sara@example.com"
    assert isinstance(user["id"], int)
    assert "password_hash" not in user


def test_sign_up_blank_first_name(tmp_data: Path) -> None:
    """Blank first name raises exact message 1."""
    init_db()
    with pytest.raises(EduMindError) as exc_info:
        sign_up("   ", "sara@example.com", "password123")
    assert exc_info.value.user_message == "Please enter your first name."
    assert exc_info.value.where == "auth"


def test_sign_up_invalid_email(tmp_data: Path) -> None:
    """Invalid email raises exact message 3."""
    init_db()
    with pytest.raises(EduMindError) as exc_info:
        sign_up("Sara", "sara.example.com", "password123")
    assert exc_info.value.user_message == "Please enter a valid email address."
    assert exc_info.value.where == "auth"


def test_sign_up_short_password(tmp_data: Path) -> None:
    """Password shorter than minimum length raises exact message 4."""
    init_db()
    with pytest.raises(EduMindError) as exc_info:
        sign_up("Sara", "sara@example.com", "abc123")
    assert exc_info.value.user_message == "Password must be at least 8 characters."
    assert exc_info.value.where == "auth"


def test_sign_up_duplicate_email(tmp_data: Path) -> None:
    """Signing up the same email twice raises duplicate email error."""
    init_db()
    sign_up("Sara", "sara@example.com", "password123")
    with pytest.raises(EduMindError) as exc_info:
        sign_up("Sara", "sara@example.com", "password123")
    assert exc_info.value.user_message == "An account with this email already exists."


def test_log_in_success_after_signup(tmp_data: Path) -> None:
    """log_in with uppercase email and correct password succeeds after sign_up."""
    init_db()
    sign_up("Sara", "  Sara@Example.com ", "password123")
    user = log_in("SARA@example.com", "password123")
    assert user["first_name"] == "Sara"
    assert user["email"] == "sara@example.com"
    assert isinstance(user["id"], int)
    assert "password_hash" not in user


def test_log_in_wrong_password(tmp_data: Path) -> None:
    """Wrong password raises 'Email or password is incorrect.'."""
    init_db()
    sign_up("Sara", "sara@example.com", "password123")
    with pytest.raises(EduMindError) as exc_info:
        log_in("sara@example.com", "wrong-pass")
    assert exc_info.value.user_message == "Email or password is incorrect."
    assert exc_info.value.where == "auth"


def test_log_in_unknown_email(tmp_data: Path) -> None:
    """Unknown email raises 'Email or password is incorrect.'."""
    init_db()
    with pytest.raises(EduMindError) as exc_info:
        log_in("unknown@example.com", "password123")
    assert exc_info.value.user_message == "Email or password is incorrect."
    assert exc_info.value.where == "auth"


def test_log_in_empty_password(tmp_data: Path) -> None:
    """Empty password raises 'Please enter your email and password.'."""
    init_db()
    with pytest.raises(EduMindError) as exc_info:
        log_in("sara@example.com", "")
    assert exc_info.value.user_message == "Please enter your email and password."
    assert exc_info.value.where == "auth"

