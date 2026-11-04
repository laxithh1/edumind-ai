"""chunk_pages cuts pages into small passages that keep their page number."""

from pathlib import Path

import pytest

from edumind.errors import EduMindError
from edumind.models import PageText
from edumind.rag.chunker import chunk_pages
from edumind.rag.pdf_reader import extract_pages


def long_page() -> PageText:
    """One page of about 2,000 characters made of numbered sentences."""
    text = ""
    n = 1
    while len(text) < 2000:
        text += f"Sentence number {n} is here. "
        n += 1
    return PageText(page_number=1, text=text[:2000].strip())


def test_sample_gives_12_chunks(fixtures_dir: Path) -> None:
    """Each short page of sample.pdf becomes exactly one chunk."""
    chunks = chunk_pages(extract_pages(fixtures_dir / "sample.pdf"), source_id=1)
    assert len(chunks) == 12
    assert [c.page_number for c in chunks] == list(range(1, 13))
    assert [c.chunk_index for c in chunks] == list(range(12))


def test_chunk_4_is_page_5(fixtures_dir: Path) -> None:
    """The chunk with index 4 comes from page 5 and holds the primary key sentence."""
    chunks = chunk_pages(extract_pages(fixtures_dir / "sample.pdf"), source_id=1)
    chunk = next(c for c in chunks if c.chunk_index == 4)
    assert chunk.page_number == 5
    assert "primary key" in chunk.text


def test_long_page_splits_with_overlap() -> None:
    """A 2,000 character page splits into chunks of at most 800 that overlap."""
    chunks = chunk_pages([long_page()], source_id=1, chunk_size=800, overlap=150)
    assert len(chunks) >= 3
    assert all(len(c.text) <= 800 for c in chunks)
    assert {c.page_number for c in chunks} == {1}
    for before, after in zip(chunks, chunks[1:]):
        start = after.text[:20]
        assert start in before.text[-200:]


def test_chunks_are_in_page_and_start_at_word() -> None:
    """Every chunk is found in its page and starts at a word boundary."""
    page = long_page()
    for chunk in chunk_pages([page], source_id=1, chunk_size=800, overlap=150):
        position = page.text.find(chunk.text)
        assert position >= 0
        assert position == 0 or page.text[position - 1] in " \n"


def test_empty_pages_are_skipped() -> None:
    """An empty page gives no chunk."""
    pages = [PageText(1, "Hello world."), PageText(2, ""), PageText(3, "Bye.")]
    chunks = chunk_pages(pages, source_id=1)
    assert len(chunks) == 2
    assert [c.page_number for c in chunks] == [1, 3]


def test_overlap_too_big_raises() -> None:
    """Overlap equal to the chunk size is rejected."""
    with pytest.raises(EduMindError) as info:
        chunk_pages([PageText(1, "Hello world.")], source_id=1, chunk_size=800, overlap=800)
    assert info.value.user_message == "Chunk overlap must be smaller than chunk size."
