"""extract_pages reads every page with the right page number and rejects bad files clearly."""

from pathlib import Path

import pytest

from edumind import config
from edumind.errors import EduMindError, NoTextError
from edumind.rag.pdf_reader import extract_pages


def test_sample_has_12_numbered_pages(fixtures_dir: Path) -> None:
    """sample.pdf gives 12 pages numbered 1 to 12."""
    pages = extract_pages(fixtures_dir / "sample.pdf")
    assert len(pages) == 12
    assert [p.page_number for p in pages] == list(range(1, 13))


def test_sample_page_5_text(fixtures_dir: Path) -> None:
    """Page 5 holds the primary key sentence."""
    pages = extract_pages(fixtures_dir / "sample.pdf")
    assert pages[4].page_number == 5
    assert "A primary key uniquely identifies each row in a table." in pages[4].text


def test_second_has_3_pages(fixtures_dir: Path) -> None:
    """second.pdf gives 3 pages and page 3 holds the TCP sentence."""
    pages = extract_pages(fixtures_dir / "second.pdf")
    assert len(pages) == 3
    assert "TCP provides reliable" in pages[2].text


def test_scanned_raises_no_text_error(fixtures_dir: Path) -> None:
    """A PDF with only an image raises NoTextError with the exact message."""
    with pytest.raises(NoTextError) as info:
        extract_pages(fixtures_dir / "scanned.pdf")
    assert info.value.user_message == (
        "No readable text found. This looks like a scanned PDF, which isn't supported yet."
    )


def test_not_a_pdf_raises(fixtures_dir: Path) -> None:
    """A text file with a .pdf name is rejected as not a valid PDF."""
    with pytest.raises(EduMindError) as info:
        extract_pages(fixtures_dir / "not_a_pdf.pdf")
    assert info.value.user_message == "This file isn't a valid PDF."


def test_missing_file_raises(fixtures_dir: Path) -> None:
    """A file that doesn't exist gives a 'File not found' message."""
    with pytest.raises(EduMindError) as info:
        extract_pages(fixtures_dir / "missing.pdf")
    assert info.value.user_message.startswith("File not found")


def test_file_too_large_raises(fixtures_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A file above MAX_FILE_MB is rejected."""
    monkeypatch.setattr(config, "MAX_FILE_MB", 0.0001)
    with pytest.raises(EduMindError) as info:
        extract_pages(fixtures_dir / "sample.pdf")
    assert "is larger than" in info.value.user_message
