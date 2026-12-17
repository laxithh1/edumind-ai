"""Tests for highlighting only the part of a cited page that backs up the answer."""

import re
from pathlib import Path

import fitz
import pytest

from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.models import Citation, RetrievedChunk
from edumind.rag import answerer, indexer, pdf_viewer
from edumind.rag.highlighter import claim_sentences, passage_units, pick_highlight, quoted_highlight, repeated_lines
from edumind.rag.quiz_generator import generate_quiz
from tests.fakes import FakeLLM

# One slide of a real lecture (the footer line is on every page).
SLIDE = """What Is BFS?
Breadth-First Search (BFS):
Explores layer by layer.
Uses a queue.
Good for shortest paths in unweighted graphs.
Visit all neighbors first
Then move to the next level
B. Sen (Nisantasi University)"""


@pytest.fixture
def slide_pdf(tmp_path: Path) -> Path:
    """A one-page PDF with SLIDE on it, one line per text line."""
    path = tmp_path / "slide.pdf"
    doc = fitz.open()
    page = doc.new_page()
    for row, line in enumerate(SLIDE.splitlines()):
        page.insert_text((60, 80 + row * 24), line, fontsize=13)
    doc.save(path)
    doc.close()
    return path


def _highlighted_text(pdf_bytes: bytes) -> list[str]:
    """The text under every highlight on page 1."""
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        page = doc[0]
        return [page.get_textbox(annot.rect).strip() for annot in page.annots() or []]


def test_passage_units_join_broken_sentences() -> None:
    """A line that goes on (no ending, next line starts small) is joined; very short lines are dropped."""
    units = passage_units("A primary key is a column that\nuniquely identifies each row.\n12\nForeign keys link tables.")
    assert units == ["A primary key is a column that uniquely identifies each row.", "Foreign keys link tables."]


def test_claim_sentences_keep_only_the_cited_ones() -> None:
    """Only sentences with the marker are kept, without citation marks or Markdown."""
    text = "BFS uses a **queue** [1]. DFS uses a stack [2].\n- It finds shortest paths [1]"
    assert claim_sentences(text, "[1]") == ["BFS uses a queue .", "It finds shortest paths"]


@pytest.mark.parametrize(
    "claim, expected",
    [
        ("BFS is the right choice for shortest paths when edges have no weights.", "Good for shortest paths in unweighted graphs."),
        ("BFS relies on a queue data structure.", "Uses a queue."),
    ],
)
def test_pick_highlight_finds_the_matching_line(claim: str, expected: str) -> None:
    """The line that backs up the claim is picked, not the whole slide."""
    picked = pick_highlight(SLIDE, [claim]).splitlines()
    assert expected in picked
    assert len(picked) <= 3


def test_pick_highlight_never_picks_the_footer() -> None:
    """The footer line is never highlighted, whatever the claim."""
    for claim in ["BFS explores layer by layer.", "Breadth-first search uses a queue.", "BFS visits all neighbours before going deeper."]:
        assert "B. Sen (Nisantasi University)" not in pick_highlight(SLIDE, [claim])


def test_pick_highlight_returns_nothing_for_unrelated_claims() -> None:
    """A claim that no line backs up (the fact may be in a picture) highlights nothing."""
    assert pick_highlight(SLIDE, ["The capital of France is Paris and it has many museums."]) == ""
    assert pick_highlight(SLIDE, []) == ""


def test_quoted_highlight_checks_the_quote_is_really_there() -> None:
    """A quote is kept when it is in the passage (across a line break, any case); an invented one is dropped."""
    assert quoted_highlight(SLIDE, ["uses a queue. good for shortest paths"]) == "Uses a queue. Good for shortest paths"
    assert quoted_highlight(SLIDE, ["BFS always uses a stack"]) == ""
    assert quoted_highlight(SLIDE, ['"Explores layer by layer."']) == "Explores layer by layer."


def test_viewer_highlights_only_the_picked_line(slide_pdf: Path) -> None:
    """With a picked line, only that line is highlighted on the page."""
    marked = _highlighted_text(pdf_viewer.highlighted_pdf(slide_pdf, 1, SLIDE, "Uses a queue."))
    assert marked == ["Uses a queue."]


def test_viewer_highlights_nothing_when_nothing_matched(slide_pdf: Path) -> None:
    """picked="" (no line matched) highlights nothing."""
    assert _highlighted_text(pdf_viewer.highlighted_pdf(slide_pdf, 1, SLIDE, "")) == []


def test_viewer_falls_back_to_the_whole_passage(slide_pdf: Path) -> None:
    """Older citations (None), or picked lines that aren't on the page, highlight the whole passage as before."""
    for picked in (None, "A line that is not on this page at all"):
        marked = _highlighted_text(pdf_viewer.highlighted_pdf(slide_pdf, 1, SLIDE, picked))
        assert len(marked) > 3
        assert "Uses a queue." in marked


def test_old_saved_citations_have_no_highlight() -> None:
    """A citation saved before highlights existed loads with highlight None; new ones keep theirs."""
    old = {"number": 1, "file_name": "a.pdf", "page_number": 2, "text": "x"}
    assert Citation.from_dict(old).highlight is None
    new = Citation(1, "a.pdf", 2, "x", "Uses a queue.")
    assert Citation.from_dict(new.to_dict()).highlight == "Uses a queue."


def _chunk(text: str = SLIDE) -> RetrievedChunk:
    """A retrieved passage from slide.pdf page 15."""
    return RetrievedChunk(chunk_id=1, source_id=1, file_name="slide.pdf", page_number=15, text=text, score=0.8)


def test_answer_quotes_set_the_highlight_and_are_hidden() -> None:
    """[QUOTE 1] lines are removed from the answer and become the highlight of citation 1."""
    reply = "BFS uses a queue [1].\n\n[QUOTE 1] Uses a queue."
    text, quotes = answerer._split_quotes(reply)
    text, citations = answerer._extract_citations(text, [_chunk()], quotes)
    assert text == "BFS uses a queue [1]."
    assert citations[0].highlight == "Uses a queue."


def test_invented_quote_falls_back_to_the_closest_line() -> None:
    """A quote that isn't in the passage is not trusted: the closest real line is highlighted instead."""
    text, quotes = answerer._split_quotes("BFS needs a queue [1].\n[QUOTE 1] BFS needs a queue to work")
    _, citations = answerer._extract_citations(text, [_chunk()], quotes)
    assert citations[0].highlight == "Uses a queue."


def test_answer_without_citations_has_none(tmp_data: Path, fixtures_dir: Path) -> None:
    """A casual answer with no [n] (like 'Is this course easy?') shows no citations at all."""
    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    notebook_id = create_notebook(user_id, "Databases")
    indexer.index_source(user_id, notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    fake = FakeLLM("It's a friendly course if you keep up with each chapter. Good luck!")
    answer = answerer.answer_question(user_id, notebook_id, "Is this course easy?", llm=fake)
    assert answer.citations == []
    assert "Never put a citation on every sentence by habit." in " ".join(fake.calls[0]["system"].split())
    assert "[QUOTE n]" in fake.calls[0]["system"]


def test_quiz_quote_sets_the_highlight(tmp_data: Path, fixtures_dir: Path) -> None:
    """A quiz question's quote becomes the highlight; a question without a quote still works."""
    import json

    init_db()
    user_id = create_user("Sara", "sara@example.com", "hash")
    notebook_id = create_notebook(user_id, "Databases")
    indexer.index_source(user_id, notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    def fake_llm(system: str, messages: list[dict], **kwargs: object):
        """Like the AI: cite the passage (in whatever order they came) that holds the primary key page."""
        sent = messages[0]["content"]
        source = int(re.search(r"\[(\d+)\] \(sample\.pdf, p\. 5\)", sent).group(1))
        question = {"question": "What identifies a row?", "options": ["A primary key", "A view", "A join", "An index"],
                    "correct_index": 0, "explanation": "The primary key does.", "source": source}
        items = [dict(question, quote="A primary key uniquely identifies each row")] + [dict(question) for _ in range(4)]
        return FakeLLM(json.dumps({"questions": items}))(system, messages, **kwargs)

    questions = generate_quiz(user_id, notebook_id, 5, llm=fake_llm)
    assert len(questions) == 5
    assert questions[0].citation.highlight == "A primary key uniquely identifies each row"


def test_multi_line_quotes_are_all_hidden() -> None:
    """A quote that goes on over more lines, or uses ' / ', is hidden completely and split into parts."""
    reply = "BFS uses a queue [1].\n\n[QUOTE 1] Uses a queue.\nGood for shortest paths\n[QUOTE 2] Graph basics / Representing graphs"
    text, quotes = answerer._split_quotes(reply)
    assert text == "BFS uses a queue [1]."
    assert quotes == {1: ["Uses a queue.", "Good for shortest paths"], 2: ["Graph basics", "Representing graphs"]}


def test_footers_and_repeated_titles_are_found() -> None:
    """A line on most pages of a file (footer, section title) is repeated; a line on one page is not."""
    chunks = [
        {"file_name": "a.pdf", "page_number": n, "text": f"DFS and BFS\nSlide {n} idea number {n}\nB. Sen (University)"}
        for n in range(1, 11)
    ]
    chunks.append({"file_name": "b.pdf", "page_number": 1, "text": "B. Sen (University)"})
    assert repeated_lines(chunks) == {"dfs and bfs", "b. sen (university)"}


def test_footer_is_never_highlighted_even_when_quoted() -> None:
    """Even if the AI quotes the footer, it is not highlighted; a real quote next to it still is."""
    skip = {"b. sen (nisantasi university)"}
    assert quoted_highlight(SLIDE, ["B. Sen (Nisantasi University)"], skip) == ""
    assert quoted_highlight(SLIDE, ["B. Sen (Nisantasi University)", "Uses a queue."], skip) == "Uses a queue."
    assert pick_highlight(SLIDE, ["B. Sen works at Nisantasi University."], skip) != "B. Sen (Nisantasi University)"


def test_course_questions_are_answered_without_citations_rule() -> None:
    """The chat rules tell the AI not to cite general questions about the course."""
    assert 'Questions about\n   the course in general get a natural chat reply with NO citations' in answerer.SYSTEM_PROMPT
    assert '"What can you tell me about the course?"' in answerer.SYSTEM_PROMPT


def test_a_quoted_list_is_highlighted_whole() -> None:
    """When the answer is a list, every quoted item is highlighted, not just the first three."""
    quotes = ["Explores layer by layer.", "Uses a queue.", "Good for shortest paths in unweighted graphs.",
              "Visit all neighbors first", "Then move to the next level"]
    assert quoted_highlight(SLIDE, quotes).splitlines() == quotes
