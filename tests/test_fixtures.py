"""The test PDFs exist and hold exactly the content every other test expects."""

from pathlib import Path

import fitz
import pytest

FILES = ["sample.pdf", "second.pdf", "scanned.pdf", "not_a_pdf.pdf"]


def test_all_fixture_files_exist(fixtures_dir: Path) -> None:
    """All 4 fixture files are there."""
    for name in FILES:
        assert (fixtures_dir / name).is_file(), name


def test_sample_pdf_pages_and_text(fixtures_dir: Path) -> None:
    """sample.pdf has 12 pages and page 5 holds the primary key sentence."""
    with fitz.open(fixtures_dir / "sample.pdf") as doc:
        assert doc.page_count == 12
        assert "A primary key uniquely identifies each row in a table." in doc[4].get_text()


def test_second_pdf_pages_and_text(fixtures_dir: Path) -> None:
    """second.pdf has 3 pages and page 3 holds the TCP sentence."""
    with fitz.open(fixtures_dir / "second.pdf") as doc:
        assert doc.page_count == 3
        assert "TCP provides reliable, ordered delivery" in doc[2].get_text()


def test_scanned_pdf_has_no_text(fixtures_dir: Path) -> None:
    """scanned.pdf has 1 page and no extractable text."""
    with fitz.open(fixtures_dir / "scanned.pdf") as doc:
        assert doc.page_count == 1
        assert doc[0].get_text().strip() == ""


def test_not_a_pdf_cannot_be_opened(fixtures_dir: Path) -> None:
    """Opening the plain text file as a PDF raises an exception."""
    with pytest.raises(Exception):
        fitz.open(fixtures_dir / "not_a_pdf.pdf")
