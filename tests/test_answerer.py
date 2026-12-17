"""Tests for T-23: answers with citations."""

from pathlib import Path

import pytest

from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.rag import indexer
from edumind.rag.answerer import NOT_FOUND_TEXT, answer_question
from tests.fakes import FakeLLM

PK_QUESTION = "What uniquely identifies each row in a table?"


@pytest.fixture
def owner(tmp_data: Path, fixtures_dir: Path) -> tuple[int, int]:
    """A user with sample.pdf indexed. Returns (user id, notebook id)."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    notebook_id = create_notebook(user_id, "Databases")
    indexer.index_source(user_id, notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    return user_id, notebook_id


def test_answer_with_citation(owner: tuple[int, int]) -> None:
    """A reply citing [1] gives a citation to sample.pdf page 5."""
    fake = FakeLLM("A primary key uniquely identifies each row in a table [1].")
    answer = answer_question(*owner, PK_QUESTION, llm=fake)
    assert answer.found is True
    assert answer.citations[0].file_name == "sample.pdf"
    assert answer.citations[0].page_number == 5


def test_system_prompt_contents(owner: tuple[int, int]) -> None:
    """The system prompt carries the passage label and a course outline line for page 5."""
    fake = FakeLLM("Answer [1].")
    answer_question(*owner, PK_QUESTION, llm=fake)
    system = fake.calls[0]["system"]
    assert "(sample.pdf, p. 5)" in system
    assert "Course outline" in system
    assert "sample.pdf, p. 5: " in system
    assert "NOT_FOUND" not in system


def test_not_in_files_tag_sets_found_false(owner: tuple[int, int]) -> None:
    """A reply tagged [NOT_IN_FILES] has found False, keeps its citations, and the tag is removed."""
    reply = "That isn't covered in your files, but your slides focus on keys [1]."
    answer = answer_question(*owner, PK_QUESTION, llm=FakeLLM("[NOT_IN_FILES]\n" + reply))
    assert answer.found is False
    assert answer.text == reply
    assert [citation.page_number for citation in answer.citations] == [5]


def test_untagged_reply_without_citations_is_found(owner: tuple[int, int]) -> None:
    """A judgement reply with no tag and no citations still counts as found."""
    answer = answer_question(*owner, PK_QUESTION, llm=FakeLLM("Start with the chapters on keys."))
    assert answer.found is True
    assert answer.citations == []


def test_broad_question_still_asks_the_ai(owner: tuple[int, int]) -> None:
    """A broad question like the exam focus is sent to the AI instead of getting a fixed reply."""
    fake = FakeLLM("I can't know your exam, but keys and normalisation look central [1].")
    answer = answer_question(*owner, "What will the exam focus on?", llm=fake)
    assert len(fake.calls) == 1
    assert answer.text != NOT_FOUND_TEXT


def test_empty_notebook_skips_llm(owner: tuple[int, int]) -> None:
    """A notebook with no sources answers NOT_FOUND_TEXT without calling the AI."""
    empty = create_notebook(owner[0], "Empty")
    fake = FakeLLM("Should not be used")
    answer = answer_question(owner[0], empty, PK_QUESTION, llm=fake)
    assert answer.text == NOT_FOUND_TEXT
    assert len(fake.calls) == 0


def test_out_of_range_citation_removed(owner: tuple[int, int]) -> None:
    """Only citation 1 is kept and [9] is removed from the text."""
    answer = answer_question(*owner, PK_QUESTION, llm=FakeLLM("Answer [1] and [9]."))
    assert [citation.number for citation in answer.citations] == [1]
    assert "[9]" not in answer.text


def test_model_reaches_llm(owner: tuple[int, int]) -> None:
    """model='deepseek-v4-pro' reaches the fake's recorded call."""
    fake = FakeLLM("Answer [1].")
    answer_question(*owner, PK_QUESTION, llm=fake, model="deepseek-v4-pro")
    assert fake.calls[0]["model"] == "deepseek-v4-pro"


@pytest.mark.live
def test_live_answer(owner: tuple[int, int]) -> None:
    """Real DeepSeek: the same question is found with a citation on page 5."""
    answer = answer_question(*owner, PK_QUESTION)
    assert answer.found is True
    assert 5 in [citation.page_number for citation in answer.citations]


def test_follow_up_sees_chat_so_far(owner: tuple[int, int]) -> None:
    """The AI gets the earlier question and answer, old [n] numbers removed, then the new question."""
    fake = FakeLLM("It can never be NULL [1].")
    history = [
        {"role": "user", "content": PK_QUESTION},
        {"role": "assistant", "content": "A primary key uniquely identifies each row [1]."},
    ]
    answer_question(*owner, "Can it be empty?", history=history, llm=fake)
    assert fake.calls[0]["messages"] == [
        {"role": "user", "content": PK_QUESTION},
        {"role": "assistant", "content": "A primary key uniquely identifies each row ."},
        {"role": "user", "content": "Can it be empty?"},
    ]


def test_memory_keeps_only_recent_messages(owner: tuple[int, int]) -> None:
    """Only the last CHAT_MEMORY_MESSAGES messages are sent, and the list starts with a question."""
    from edumind import config

    fake = FakeLLM("Answer [1].")
    history = []
    for n in range(10):
        history += [{"role": "user", "content": f"q{n}"}, {"role": "assistant", "content": f"a{n}"}]
    answer_question(*owner, PK_QUESTION, history=history, llm=fake)
    messages = fake.calls[0]["messages"]
    assert len(messages) == config.CHAT_MEMORY_MESSAGES + 1
    assert messages[0] == {"role": "user", "content": "q7"}
    assert messages[-1] == {"role": "user", "content": PK_QUESTION}


def test_follow_up_finds_pages_of_earlier_question(owner: tuple[int, int]) -> None:
    """A vague follow-up still gets the primary key page as a passage, thanks to the earlier question."""
    fake = FakeLLM("Answer [1].")
    history = [{"role": "user", "content": PK_QUESTION}, {"role": "assistant", "content": "It is the primary key."}]
    answer_question(*owner, "Can you explain that again?", history=history, llm=fake)
    assert "(sample.pdf, p. 5)" in fake.calls[0]["system"]
