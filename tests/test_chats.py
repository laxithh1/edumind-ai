"""Tests for T-24: chat message database functions."""

from pathlib import Path

import pytest

from edumind.db.chats import add_message, clear_messages, list_messages
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.errors import EduMindError
from edumind.models import Citation


@pytest.fixture
def owner(tmp_data: Path) -> tuple[int, int]:
    """A user with a notebook. Returns (user id, notebook id)."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    return user_id, create_notebook(user_id, "Databases")


def test_messages_listed_in_order(owner: tuple[int, int]) -> None:
    """A user message then an assistant message come back in that order."""
    add_message(*owner, "user", "Question")
    add_message(*owner, "assistant", "Answer")
    assert [m["role"] for m in list_messages(*owner)] == ["user", "assistant"]


def test_citations_round_trip(owner: tuple[int, int]) -> None:
    """The Citation objects read back equal the ones saved."""
    citations = [Citation(1, "sample.pdf", 5, "A primary key…"), Citation(2, "second.pdf", 3, "TCP…")]
    add_message(*owner, "assistant", "Answer [1][2]", citations)
    assert list_messages(*owner)[0]["citations"] == citations


def test_other_user_blocked(owner: tuple[int, int]) -> None:
    """User B can't list the messages of user A's notebook."""
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Notebook not found."):
        list_messages(other, owner[1])


def test_invalid_role(owner: tuple[int, int]) -> None:
    """Role 'system' is refused."""
    with pytest.raises(EduMindError, match="Invalid message role."):
        add_message(*owner, "system", "Hi")


def test_clear_messages(owner: tuple[int, int]) -> None:
    """clear_messages returns 2 and no messages are left."""
    add_message(*owner, "user", "Question")
    add_message(*owner, "assistant", "Answer")
    assert clear_messages(*owner) == 2
    assert list_messages(*owner) == []
