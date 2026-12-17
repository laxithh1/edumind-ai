"""Show a cited page of a student's PDF as a picture, with the cited passage highlighted."""

from pathlib import Path

import fitz

from edumind import config
from edumind.db.sources import get_source, list_sources
from edumind.errors import EduMindError

HEADING_MAX_CHARS = 60  # a short first line with no sentence ending is treated as a heading
SENTENCE_ENDINGS = (".", "?", "!", ":", ";")
# Normal search, except joined letters such as the "fi" in typeset PDFs match plain letters.
SEARCH_FLAGS = fitz.TEXTFLAGS_SEARCH & ~fitz.TEXT_PRESERVE_LIGATURES


def find_source_path(user_id: int, notebook_id: int, file_name: str) -> Path:
    """Path of the student's newest ready file with this name in the notebook."""
    matches = [
        source
        for source in list_sources(user_id, notebook_id)
        if source["file_name"] == file_name and source["status"] == "ready"
    ]
    if not matches:
        raise EduMindError(f"{file_name} is no longer in this notebook.", "pdf_viewer")
    path = Path(get_source(user_id, matches[-1]["id"])["stored_path"])
    if not path.is_file():
        raise EduMindError(f"The stored copy of {file_name} is missing. Please upload it again.", "pdf_viewer")
    return path


def _lines_to_highlight(passage: str) -> list[str]:
    """The passage's lines to look for on the page, without a heading on the first line."""
    lines = [line.strip() for line in passage.splitlines() if line.strip()]
    first = lines[0] if lines else ""
    if len(lines) > 1 and len(first) <= HEADING_MAX_CHARS and not first.endswith(SENTENCE_ENDINGS):
        return lines[1:]
    return lines


def _mark_lines(page: fitz.Page, lines: list[str]) -> int:
    """Highlight each line where it is found on the page. Returns how many pieces of text were marked."""
    marked = 0
    for line in lines:
        quads = page.search_for(line, quads=True, flags=SEARCH_FLAGS)
        if quads:
            page.add_highlight_annot(quads)
            marked += len(quads)
    return marked


def _add_highlights(page: fitz.Page, passage: str, picked: str | None = None) -> int:
    """Highlight the picked lines. picked=None (older citations) or picked lines missing from the page
    highlight the whole passage; picked="" means no line matched, so nothing is highlighted."""
    if picked == "":
        return 0
    if picked:
        marked = _mark_lines(page, [line.strip() for line in picked.splitlines() if line.strip()])
        if marked:
            return marked
    return _mark_lines(page, _lines_to_highlight(passage))


def _open_pdf(path: Path) -> fitz.Document:
    """Open a stored PDF, or raise a friendly error."""
    try:
        return fitz.open(path)
    except Exception as exc:  # PyMuPDF raises several error types for broken files
        raise EduMindError("This file couldn't be opened.", "pdf_viewer") from exc


def page_count(path: Path) -> int:
    """How many pages a stored PDF has."""
    with _open_pdf(path) as doc:
        return doc.page_count


def render_page(path: Path, page_number: int, passage: str | None = None, picked: str | None = None) -> bytes:
    """One page as a PNG picture. If passage is given, it is highlighted (only the picked lines, if any).

    page_number starts at 1.
    """
    with _open_pdf(path) as doc:
        if not 1 <= page_number <= doc.page_count:
            raise EduMindError(f"This PDF has no page {page_number}.", "pdf_viewer")
        page = doc[page_number - 1]
        if passage:
            _add_highlights(page, passage, picked)
        matrix = fitz.Matrix(config.PDF_VIEW_ZOOM, config.PDF_VIEW_ZOOM)
        return page.get_pixmap(matrix=matrix, annots=True).tobytes("png")


def highlighted_pdf(path: Path, page_number: int, passage: str, picked: str | None = None) -> bytes:
    """The whole PDF as a file, with the passage highlighted on its page."""
    with _open_pdf(path) as doc:
        if not 1 <= page_number <= doc.page_count:
            raise EduMindError(f"This PDF has no page {page_number}.", "pdf_viewer")
        _add_highlights(doc[page_number - 1], passage, picked)
        return doc.tobytes()
