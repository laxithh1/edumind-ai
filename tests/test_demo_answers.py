"""Tests for the presentation mock (demo-mock branch only)."""

import unicodedata
from pathlib import Path

import fitz
import pytest

from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.errors import EduMindError
from edumind.rag import answerer, indexer, pdf_viewer, quiz_generator, summarizer

DEMO_PDFS = Path(__file__).parent.parent / "sample_data" / "demo_pdfs"
MIN_CHARS_ON_A_FULL_PAGE = 900

QUESTIONS = [
    ("What is a database?", [2, 3], "organized collection of data"),
    ("What is the difference between a primary key and a foreign key?", [5, 6], "uniquely identifies"),
    ("Which SQL statements read and change data?", [7, 8], "SELECT statement"),
    ("What is normalization?", [9, 10], "reducing data redundancy"),
    ("What does ACID stand for?", [11], "Atomicity"),
]


def _plain(text: str) -> str:
    """The text with joined letters such as "fi" split apart and all spacing made single spaces."""
    return " ".join(unicodedata.normalize("NFKC", text).split())


@pytest.fixture(params=["full-page PDF", "one-line fixture PDF"])
def owner(request: pytest.FixtureRequest, tmp_data: Path, fixtures_dir: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[int, int]:
    """Demo mode on, and a user with a sample.pdf indexed. Returns (user id, notebook id)."""
    monkeypatch.setenv("EDUMIND_DEMO_MODE", "1")
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    notebook_id = create_notebook(user_id, "Databases")
    folder = DEMO_PDFS if request.param == "full-page PDF" else fixtures_dir
    indexer.index_source(user_id, notebook_id, "sample.pdf", (folder / "sample.pdf").read_bytes())
    return user_id, notebook_id


@pytest.mark.parametrize(("question", "pages", "phrase_on_first_page"), QUESTIONS)
def test_scripted_question(owner: tuple[int, int], question: str, pages: list[int], phrase_on_first_page: str) -> None:
    """Each of the 5 questions is answered and cites the real sentence from the right pages."""
    answer = answerer.answer_question(*owner, question)
    assert answer.found is True
    assert [citation.page_number for citation in answer.citations] == pages
    assert phrase_on_first_page in answer.citations[0].text
    for citation in answer.citations:
        assert f"[{citation.number}]" in answer.text


@pytest.mark.parametrize(("question", "pages", "phrase_on_first_page"), QUESTIONS)
def test_only_the_cited_sentence_is_highlighted(
    owner: tuple[int, int], question: str, pages: list[int], phrase_on_first_page: str
) -> None:
    """Every citation highlights its sentence, on its page, and nothing else."""
    path = pdf_viewer.find_source_path(*owner, "sample.pdf")
    for citation in answerer.answer_question(*owner, question).citations:
        pdf_bytes = pdf_viewer.highlighted_pdf(path, citation.page_number, citation.text)
        with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
            marked_pages = [number for number, page in enumerate(doc, start=1) if list(page.annots() or [])]
            assert marked_pages == [citation.page_number]
            cited_page = doc[citation.page_number - 1]  # keep the page alive while using its annotations
            rectangles = [annot.rect for annot in cited_page.annots()]
            assert len(rectangles) == 1
            assert citation.text[:30] in _plain(cited_page.get_textbox(rectangles[0]))


def test_other_question_is_not_found(owner: tuple[int, int]) -> None:
    """A question outside the PDF gets the not-found message."""
    answer = answerer.answer_question(*owner, "What is the capital of France?")
    assert answer.found is False
    assert answer.text == answerer.NOT_FOUND_TEXT
    assert answer.citations == []


def test_notebook_without_the_pdf_is_not_found(owner: tuple[int, int]) -> None:
    """A scripted question in a notebook without sample.pdf is not found."""
    empty = create_notebook(owner[0], "Empty")
    assert answerer.answer_question(owner[0], empty, "What does ACID stand for?").found is False


def test_other_user_blocked(owner: tuple[int, int]) -> None:
    """Demo mode still checks who owns the notebook."""
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Notebook not found."):
        answerer.answer_question(other, owner[1], "What does ACID stand for?")


@pytest.mark.parametrize(("name", "page_total"), [("sample.pdf", 12), ("second.pdf", 3)])
def test_demo_pdfs_keep_their_shape(name: str, page_total: int, fixtures_dir: Path) -> None:
    """Same page count as the fixtures, every page full, every original line on its original page."""
    with fitz.open(DEMO_PDFS / name) as full, fitz.open(fixtures_dir / name) as original:
        assert full.page_count == page_total == original.page_count
        for number in range(page_total):
            full_text = _plain(full[number].get_text())
            assert len(full_text) >= MIN_CHARS_ON_A_FULL_PAGE, f"page {number + 1} isn't full"
            if number == 0:
                continue  # page 1 is the cover: its "test document" line was reworded on purpose
            for line in original[number].get_text().splitlines():
                assert line.strip() in full_text, f"page {number + 1} lost: {line}"


def _no_llm(*args: object, **kwargs: object) -> None:
    """Stands in for Claude: demo mode must never call it."""
    raise AssertionError("demo mode called Claude")


@pytest.mark.parametrize(("length", "pages"), [("short", [2, 4, 5, 7, 9, 11]), ("detailed", list(range(2, 13)))])
def test_demo_summary(owner: tuple[int, int], length: str, pages: list[int]) -> None:
    """Each length has its text, with every citation on its page, and Claude is never called."""
    answer = summarizer.summarize(*owner, None, length, llm=_no_llm)
    assert [citation.page_number for citation in answer.citations] == pages
    assert [citation.number for citation in answer.citations] == list(range(1, len(pages) + 1))
    for page in pages:
        assert f"(sample.pdf, p. {page})" in answer.text


@pytest.mark.parametrize("length", ["short", "detailed"])
def test_demo_summary_citations_highlight(owner: tuple[int, int], length: str) -> None:
    """Every summary citation highlights exactly one passage, on its page."""
    path = pdf_viewer.find_source_path(*owner, "sample.pdf")
    for citation in summarizer.summarize(*owner, None, length).citations:
        with fitz.open(stream=pdf_viewer.highlighted_pdf(path, citation.page_number, citation.text), filetype="pdf") as doc:
            marked = [number for number, page in enumerate(doc, start=1) if list(page.annots() or [])]
            assert marked == [citation.page_number]


@pytest.mark.parametrize("size", [5, 10, 15])
def test_demo_quiz_sizes(owner: tuple[int, int], size: int) -> None:
    """Every quiz size gets that many different, well-formed, cited questions, and all-correct scores full."""
    questions = quiz_generator.generate_quiz(*owner, size, llm=_no_llm)
    assert len(questions) == size
    assert len({question.question for question in questions}) == size
    for question in questions:
        assert len(set(question.options)) == 4
        assert 0 <= question.correct_index <= 3
        assert question.citation is not None
    answers = [question.correct_index for question in questions]
    assert quiz_generator.grade_quiz(questions, answers)[0] == size


def test_demo_quiz_correct_answers_vary(owner: tuple[int, int]) -> None:
    """The right answer isn't always in the same position."""
    questions = quiz_generator.generate_quiz(*owner, 15)
    assert {question.correct_index for question in questions} == {0, 1, 2, 3}


def test_demo_quiz_size_still_checked(owner: tuple[int, int]) -> None:
    """A size outside 5, 10 or 15 is still refused."""
    with pytest.raises(EduMindError, match="Choose 5, 10 or 15 questions."):
        quiz_generator.generate_quiz(*owner, 7)


def test_demo_tools_need_the_demo_pdf(owner: tuple[int, int], fixtures_dir: Path) -> None:
    """With only another PDF chosen, summary and quiz explain what to do instead of inventing content."""
    second = indexer.index_source(*owner, "second.pdf", (fixtures_dir / "second.pdf").read_bytes())["id"]
    with pytest.raises(EduMindError, match="Demo mode only works with the demo sample.pdf"):
        summarizer.summarize(*owner, [second], "short")
    with pytest.raises(EduMindError, match="Demo mode only works with the demo sample.pdf"):
        quiz_generator.generate_quiz(*owner, 5, source_ids=[second])


def test_demo_tools_block_other_user(owner: tuple[int, int]) -> None:
    """Demo summaries and quizzes still check who owns the notebook."""
    other = create_user("Ali", "ali@example.com", "hash")
    with pytest.raises(EduMindError, match="Notebook not found."):
        summarizer.summarize(other, owner[1], None, "short")
    with pytest.raises(EduMindError, match="Notebook not found."):
        quiz_generator.generate_quiz(other, owner[1], 5)
