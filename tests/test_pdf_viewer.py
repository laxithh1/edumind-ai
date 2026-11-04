"""Tests for opening a citation's PDF page with the passage highlighted."""

import io
from pathlib import Path

import fitz
import pytest
from streamlit.testing.v1 import AppTest

from edumind.auth.service import sign_up
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.errors import EduMindError
from edumind.models import Answer, Citation
from edumind.rag import answerer, indexer, pdf_viewer

APP_PATH = str(Path(__file__).parent.parent / "app.py")
PASSAGE = "Chapter 2 (continued)\nA primary key uniquely identifies each row in a table."
PNG_START = b"\x89PNG"


@pytest.fixture
def owner(tmp_data: Path, fixtures_dir: Path) -> tuple[int, int]:
    """A student with sample.pdf indexed. Returns (user id, notebook id)."""
    init_db()
    user = sign_up("Sara", "sara@example.com", "password123")
    notebook_id = create_notebook(user["id"], "Databases")
    indexer.index_source(user["id"], notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    return user["id"], notebook_id


def _highlights(pdf_bytes: bytes) -> dict[int, list[str]]:
    """{page number: the text under each highlight} for every page with a highlight."""
    found: dict[int, list[str]] = {}
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        for index, page in enumerate(doc, start=1):
            for annot in page.annots() or []:
                found.setdefault(index, []).append(page.get_textbox(annot.rect).strip())
    return found


def test_finds_the_students_file(owner: tuple[int, int]) -> None:
    """The stored file of sample.pdf is found and has 12 pages."""
    path = pdf_viewer.find_source_path(*owner, "sample.pdf")
    assert pdf_viewer.page_count(path) == 12


def test_other_user_blocked(owner: tuple[int, int]) -> None:
    """Another student can't open this notebook's file."""
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Notebook not found."):
        pdf_viewer.find_source_path(other, owner[1], "sample.pdf")


def test_removed_file_gives_friendly_error(owner: tuple[int, int]) -> None:
    """A file that isn't in the notebook gives a friendly message."""
    with pytest.raises(EduMindError, match="no longer in this notebook"):
        pdf_viewer.find_source_path(*owner, "gone.pdf")


def test_highlight_is_on_the_cited_page_without_the_heading(owner: tuple[int, int]) -> None:
    """Only page 5 is highlighted, on the sentence and not the chapter heading."""
    path = pdf_viewer.find_source_path(*owner, "sample.pdf")
    highlights = _highlights(pdf_viewer.highlighted_pdf(path, 5, PASSAGE))
    assert list(highlights) == [5]
    assert any("primary key uniquely identifies" in text for text in highlights[5])
    assert not any("Chapter 2" in text for text in highlights[5])


def test_render_page_makes_a_picture(owner: tuple[int, int]) -> None:
    """A page renders as PNG, and highlighting changes the picture."""
    path = pdf_viewer.find_source_path(*owner, "sample.pdf")
    plain = pdf_viewer.render_page(path, 5)
    marked = pdf_viewer.render_page(path, 5, PASSAGE)
    assert plain.startswith(PNG_START)
    assert marked.startswith(PNG_START)
    assert plain != marked


def test_missing_page(owner: tuple[int, int]) -> None:
    """A page that doesn't exist gives a friendly message."""
    path = pdf_viewer.find_source_path(*owner, "sample.pdf")
    with pytest.raises(EduMindError, match="This PDF has no page 99."):
        pdf_viewer.render_page(path, 99)


def test_passage_not_on_page_still_shows_page(owner: tuple[int, int]) -> None:
    """If the passage can't be found, the page still opens with no highlight."""
    path = pdf_viewer.find_source_path(*owner, "sample.pdf")
    assert pdf_viewer.render_page(path, 5, "Text that isn't on this page.").startswith(PNG_START)
    assert _highlights(pdf_viewer.highlighted_pdf(path, 5, "Text that isn't on this page.")) == {}


def test_citation_button_opens_viewer(owner: tuple[int, int], monkeypatch: pytest.MonkeyPatch) -> None:
    """In the app, clicking 'Open PDF at page 5' opens the viewer on page 5."""
    citation = Citation(1, "sample.pdf", 5, PASSAGE)
    monkeypatch.setattr(answerer, "answer_question", lambda *a, **k: Answer("A key [1].", [citation], True))
    at = AppTest.from_file(APP_PATH, default_timeout=120)
    at.run()
    at.text_input(key="login_email").input("sara@example.com")
    at.text_input(key="login_password").input("password123")
    next(b for b in at.button if b.label == "Log in").click().run()
    next(b for b in at.button if b.label == "Open").click().run()
    at.chat_input[0].set_value("What is a primary key?").run()

    next(b for b in at.button if b.label == "Open PDF at page 5").click().run()
    assert not at.exception
    assert not at.error
    assert any("Page 5 of 12" in md.value for md in at.markdown)


def test_highlight_finds_text_with_joined_letters(tmp_path: Path) -> None:
    """A passage is still highlighted when the PDF typesets "fi" as one joined character."""
    memory = io.BytesIO()
    writer = fitz.DocumentWriter(memory)
    story = fitz.Story(html="<p>A primary key uniquely identifies each row in a table.</p>")
    story.place(fitz.Rect(50, 50, 500, 700))
    device = writer.begin_page(fitz.paper_rect("a4"))
    story.draw(device)
    writer.end_page()
    writer.close()
    path = tmp_path / "ligatures.pdf"
    path.write_bytes(memory.getvalue())

    pdf_bytes = pdf_viewer.highlighted_pdf(path, 1, "A primary key uniquely identifies each row in a table.")
    assert list(_highlights(pdf_bytes)) == [1]
