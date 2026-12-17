"""Tests for T-27: the summarizer."""

from pathlib import Path

import pytest

from edumind import config
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.errors import EduMindError
from edumind.rag import indexer
from edumind.rag.summarizer import summarize
from tests.fakes import FakeLLM


@pytest.fixture
def library(tmp_data: Path, fixtures_dir: Path) -> dict:
    """A user with sample.pdf and second.pdf indexed into one notebook."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    notebook_id = create_notebook(user_id, "Databases")
    ids = {}
    for name in ("sample.pdf", "second.pdf"):
        source = indexer.index_source(user_id, notebook_id, name, (fixtures_dir / name).read_bytes())
        ids[name] = source["id"]
    return {"user_id": user_id, "notebook_id": notebook_id, "ids": ids}


def _sent_text(fake: FakeLLM, call: int = 0) -> str:
    """The system prompt and user message of one recorded call, joined."""
    return fake.calls[call]["system"] + fake.calls[call]["messages"][0]["content"]


def test_short_summary_one_call(library: dict) -> None:
    """A short summary makes 1 call that has the page label and the short rules (1-2 pages, one line each)."""
    fake = FakeLLM("Summary")
    summarize(library["user_id"], library["notebook_id"], [library["ids"]["sample.pdf"]], "short", llm=fake)
    assert len(fake.calls) == 1
    sent = _sent_text(fake)
    assert "(sample.pdf, p. 5)" in sent
    assert "250 to 450 words" in sent
    assert "1-2 pages" in sent
    assert "quick review just before an exam" in sent
    assert "Each bullet is ONE short line" in sent
    assert "No explanations, no examples" in sent
    assert fake.calls[0]["max_tokens"] == 4000
    assert fake.calls[0]["think"] is False


def test_detailed_summary_rules(library: dict) -> None:
    """A detailed summary asks for 3-5 pages with explanations, definitions, examples and key terms."""
    fake = FakeLLM("Summary")
    summarize(library["user_id"], library["notebook_id"], None, "detailed", llm=fake)
    sent = _sent_text(fake)
    assert "1300 to 2000 words" in sent
    assert "3-5 pages" in sent
    assert "learning the topic properly" in sent
    assert "**Definition:**" in sent
    assert "**Example:**" in sent
    assert "## Key terms" in sent
    assert "ONE short line" not in sent
    assert fake.calls[0]["max_tokens"] == 8000
    assert fake.calls[0]["think"] is False


def test_citation_found_in_output(library: dict) -> None:
    """A bullet ending with (sample.pdf, p. 5) gives one citation."""
    fake = FakeLLM("## Keys\n- A primary key identifies rows (sample.pdf, p. 5)")
    answer = summarize(library["user_id"], library["notebook_id"], None, "short", llm=fake)
    assert len(answer.citations) == 1
    assert (answer.citations[0].file_name, answer.citations[0].page_number) == ("sample.pdf", 5)


def test_long_material_is_split_and_combined(library: dict, monkeypatch: pytest.MonkeyPatch) -> None:
    """Above the limit: more than 2 calls, and the last one starts with 'Combine'."""
    monkeypatch.setattr(config, "SUMMARY_DIRECT_LIMIT_CHARS", 300)
    fake = FakeLLM("Part summary")
    summarize(library["user_id"], library["notebook_id"], None, "short", llm=fake)
    assert len(fake.calls) > 2
    assert fake.calls[-1]["messages"][0]["content"].startswith("Combine")


def _bullets(count: int) -> str:
    """A summary with count one-line bullets under one headline."""
    return "# Keys\n## Primary keys\n" + "\n".join(
        f"- Point {i}: a primary key identifies each row (sample.pdf, p. 5)" for i in range(count)
    )


def test_too_long_summary_is_shortened_once(library: dict) -> None:
    """A short summary whose PDF is over 2 pages is sent back once to be shortened; the shorter one is kept."""
    fake = FakeLLM([_bullets(150), _bullets(20)])
    answer = summarize(library["user_id"], library["notebook_id"], None, "short", llm=fake)
    assert len(fake.calls) == 2
    request = fake.calls[1]["messages"][0]["content"]
    assert "must be at most 2 pages" in request
    assert "Point 149" in request  # the long summary is sent to be shortened
    assert answer.text == _bullets(20)


def test_summary_within_limit_is_kept(library: dict) -> None:
    """A short summary that fits in 2 pages is not shortened."""
    fake = FakeLLM(_bullets(20))
    summarize(library["user_id"], library["notebook_id"], None, "short", llm=fake)
    assert len(fake.calls) == 1


def test_detailed_allows_five_pages(library: dict) -> None:
    """The same 150 bullets are too long for short but fine for detailed (3-5 pages)."""
    fake = FakeLLM(_bullets(150))
    summarize(library["user_id"], library["notebook_id"], None, "detailed", llm=fake)
    assert len(fake.calls) == 1


def test_invalid_length(library: dict) -> None:
    """Length 'medium' is refused."""
    with pytest.raises(EduMindError, match="Choose a short or detailed summary."):
        summarize(library["user_id"], library["notebook_id"], None, "medium", llm=FakeLLM("x"))


def test_no_ready_sources(library: dict) -> None:
    """A notebook with no ready sources is refused."""
    empty = create_notebook(library["user_id"], "Empty")
    with pytest.raises(EduMindError, match="Upload at least one ready source first."):
        summarize(library["user_id"], empty, None, "short", llm=FakeLLM("x"))


def test_source_filter(library: dict) -> None:
    """With only second.pdf chosen, sample.pdf is not sent."""
    fake = FakeLLM("Summary")
    summarize(library["user_id"], library["notebook_id"], [library["ids"]["second.pdf"]], "short", llm=fake)
    assert "second.pdf" in _sent_text(fake)
    assert "sample.pdf" not in _sent_text(fake)


@pytest.mark.live
def test_live_summary(library: dict) -> None:
    """Real DeepSeek: a short summary of sample.pdf cites it."""
    answer = summarize(library["user_id"], library["notebook_id"], [library["ids"]["sample.pdf"]], "short")
    assert "(sample.pdf, p." in answer.text
