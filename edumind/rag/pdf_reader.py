"""Step one of the AI pipeline: read the text of a PDF, page by page."""

import re
import sys
from pathlib import Path

import fitz

from edumind import config
from edumind.errors import EduMindError, NoTextError, log_info
from edumind.models import PageText

MIN_TEXT_CHARS = 20  # fewer non-space characters than this in the whole file means "scanned"
# Normal text extraction, except joined letters such as the "fi" in typeset PDFs become plain letters.
TEXT_FLAGS = fitz.TEXTFLAGS_TEXT & ~fitz.TEXT_PRESERVE_LIGATURES


def clean_text(raw: str) -> str:
    """Strip each line, drop empty lines, join with newlines and squeeze runs of spaces."""
    lines = [line.strip() for line in raw.splitlines()]
    text = "\n".join(line for line in lines if line)
    return re.sub(r" {2,}", " ", text)


def extract_pages(file_path: str | Path) -> list[PageText]:
    """Return the cleaned text of every page. Raises EduMindError for files we can't read."""
    path = Path(file_path)
    if not path.is_file():
        raise EduMindError(f"File not found: {path.name}", "pdf_reader")

    if path.stat().st_size > config.MAX_FILE_MB * 1024 * 1024:
        raise EduMindError(
            f"This file is larger than {config.MAX_FILE_MB} MB. Please upload a smaller PDF.", "pdf_reader"
        )

    try:
        doc = fitz.open(path)
    except Exception as exc:  # PyMuPDF raises several error types for broken files
        raise EduMindError("This file isn't a valid PDF.", "pdf_reader") from exc

    with doc:
        if doc.needs_pass:
            raise EduMindError(
                "This PDF is password-protected. Please remove the password and upload it again.", "pdf_reader"
            )
        if doc.page_count > config.MAX_PAGES:
            raise EduMindError(
                f"This PDF has more than {config.MAX_PAGES} pages. Please split it into smaller files.",
                "pdf_reader",
            )
        # Empty pages are kept with text "" so page numbers stay correct.
        pages = [
            PageText(page_number=index + 1, text=clean_text(page.get_text("text", flags=TEXT_FLAGS)))
            for index, page in enumerate(doc)
        ]

    visible_chars = sum(len(re.sub(r"\s", "", page.text)) for page in pages)
    if visible_chars < MIN_TEXT_CHARS:
        raise NoTextError(
            "No readable text found. This looks like a scanned PDF, which isn't supported yet.", "pdf_reader"
        )
    return pages


if __name__ == "__main__":
    # Try it:  python -m edumind.rag.pdf_reader tests/fixtures/sample.pdf
    try:
        result = extract_pages(sys.argv[1])
    except EduMindError:
        sys.exit(1)  # the error line was already printed when it was raised
    log_info("pdf_reader", f"{len(result)} pages")
    for item in result:
        log_info("pdf_reader", f"page {item.page_number}: {item.text[:80]!r}")
