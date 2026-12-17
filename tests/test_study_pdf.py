"""Tests for the summary PDF: layout, citations, page numbers, languages and page counts."""

import fitz

from edumind.models import Citation, QuizQuestion
from edumind.rag.study_pdf import build_quiz_pdf, build_summary_pdf, markdown_to_html, page_count

CREATED = "2026-12-17T10:00:00"


def _text(pdf_bytes: bytes) -> str:
    """All the text in a PDF, pages joined."""
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        return "\n".join(page.get_text() for page in doc)


def _short_markdown(headlines: int = 6, bullets: int = 5) -> str:
    """A realistic short summary: headlines with one-line bullets (about 450 words with citations)."""
    lines = ["# Graph Algorithms"]
    for h in range(1, headlines + 1):
        lines.append(f"## Topic {h}")
        for b in range(1, bullets + 1):
            lines.append(f"- **Term {h}.{b}**: one main point about the topic in a few words (slides.pdf, p. {h + b})")
    return "\n".join(lines)


def _detailed_markdown(headlines: int = 8) -> str:
    """A realistic detailed summary: explanations, definitions, examples and key terms (about 1650 words)."""
    explanation = " ".join(["This sentence explains the idea clearly so a student can learn it properly."] * 5)
    lines = ["# Graph Algorithms"]
    for h in range(1, headlines + 1):
        lines += [
            f"## Topic {h}",
            f"{explanation} (slides.pdf, p. {h})",
            "",
            f"{explanation} (slides.pdf, p. {h + 1})",
            "",
            f"**Definition:** Topic {h} is the idea described above, in clear words for the student. (slides.pdf, p. {h})",
            "",
            f"**Example:** A small graph A, B, C shows how topic {h} works step by step. (slides.pdf, p. {h + 2})",
        ]
    lines.append("## Key terms")
    lines += [f"- **Term {i}**: its meaning in one line (slides.pdf, p. {i})" for i in range(1, 13)]
    return "\n\n".join(lines)


def test_markdown_to_html_basics() -> None:
    """Headings, bullets, numbered lists, paragraphs and bold become HTML."""
    out = markdown_to_html("## Keys\n- A **primary** key\n1. First\n\nA paragraph\nthat continues.")
    assert "<h2>Keys</h2>" in out
    assert "<ul><li>A <b>primary</b> key</li></ul>" in out.replace("\n", "")
    assert "<ol><li>First</li></ol>" in out.replace("\n", "")
    assert "<p>A paragraph that continues.</p>" in out


def test_markdown_is_escaped() -> None:
    """Text such as <script> or a < b is shown as text, not read as HTML."""
    out = markdown_to_html("- if a < b then <script>")
    assert "&lt; b" in out and "&lt;script&gt;" in out
    assert "<script>" not in out


def test_citations_are_small_and_headings_have_none() -> None:
    """Citations get the small 'cite' style; a citation on a heading is removed."""
    out = markdown_to_html("## Keys (slides.pdf, p. 3)\n- A key (slides.pdf, p. 5)")
    assert "<h2>Keys</h2>" in out
    assert '<span class="cite">(slides.pdf, p.&#160;5)</span>' in out


def test_pdf_has_title_purpose_and_page_numbers() -> None:
    """The PDF starts with the title and what the summary is for, and every page is numbered."""
    pdf = build_summary_pdf(_short_markdown(), "short", "Algoritma Analizi", CREATED)
    text = _text(pdf)
    assert text.startswith("Graph Algorithms")
    assert "Short summary · quick review before an exam · Algoritma Analizi · 2026-12-17" in text
    pages = page_count(pdf)
    assert f"page {pages} of {pages}" in text


def test_detailed_purpose_line() -> None:
    """A detailed PDF says it is for learning the topic."""
    text = _text(build_summary_pdf(_detailed_markdown(), "detailed", "Algoritma Analizi", CREATED))
    assert "Detailed summary · for learning the topic properly" in text


def test_one_source_is_named_once() -> None:
    """With one file, it is named at the top and citations shrink to (p. N)."""
    text = _text(build_summary_pdf(_short_markdown(), "short", "Graphs", CREATED))
    assert "Source: slides.pdf" in text
    assert "(p. 2)" in text.replace("\xa0", " ")
    assert "(slides.pdf, p." not in text


def test_several_sources_keep_file_names() -> None:
    """With two files, every citation keeps its file name."""
    markdown = "# Notes\n## A\n- One (a.pdf, p. 1)\n- Two (b.pdf, p. 2)"
    text = _text(build_summary_pdf(markdown, "short", "Notes", CREATED)).replace("\xa0", " ")
    assert "(a.pdf, p. 1)" in text and "(b.pdf, p. 2)" in text
    assert "Source:" not in text


def test_missing_title_uses_notebook_name() -> None:
    """A summary without a '# ' title gets the notebook name as its title."""
    text = _text(build_summary_pdf("## A\n- One (a.pdf, p. 1)", "short", "Databases", CREATED))
    assert text.startswith("Databases")


def test_turkish_and_arabic_text_survive() -> None:
    """Turkish letters and Arabic are kept in the PDF text (course files can be in either)."""
    markdown = "# Çizge Algoritmaları\n## Giriş\n- Ağaç, düğüm, kenar: şu ığüöç İĞÜŞÖÇ (ders.pdf, p. 1)\n- الخوارزميات (ders.pdf, p. 2)"
    text = _text(build_summary_pdf(markdown, "short", "Algoritma", CREATED))
    assert "Çizge Algoritmaları" in text
    assert "ığüöç İĞÜŞÖÇ" in text


def test_short_summary_fits_one_or_two_pages() -> None:
    """A short summary of the size the AI is asked for (about 450 words with citations) is 1-2 pages."""
    pdf = build_summary_pdf(_short_markdown(), "short", "Graphs", CREATED)
    assert 1 <= page_count(pdf) <= 2


def test_detailed_summary_is_three_to_five_pages() -> None:
    """A detailed summary of the size the AI is asked for (about 1650 words) is 3-5 pages."""
    markdown = _detailed_markdown()
    assert 1300 <= len(markdown.split()) <= 2000
    pdf = build_summary_pdf(markdown, "detailed", "Graphs", CREATED)
    assert 3 <= page_count(pdf) <= 5


def _quiz(count: int) -> list[QuizQuestion]:
    """count questions; the right answer moves through A, B, C, D."""
    return [
        QuizQuestion(
            f"Question {n}: which one is right?",
            [f"Option {letter}{n}" for letter in "ABCD"],
            (n - 1) % 4,
            f"Your slides explain answer {n}.",
            Citation(1, "slides.pdf", n + 2, "passage"),
        )
        for n in range(1, count + 1)
    ]


def _page_texts(pdf_bytes: bytes) -> list[str]:
    """The text of each page."""
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        return [page.get_text() for page in doc]


def test_quiz_pdf_questions_then_answer_key() -> None:
    """Questions with A-D options first; the answer key starts on its own, last page."""
    pages = _page_texts(build_quiz_pdf(_quiz(5), "Databases", CREATED))
    assert len(pages) == 2
    assert pages[0].startswith("Quiz: Databases")
    assert "5 questions · Databases · 2026-12-17" in pages[0]
    assert "1. Question 1: which one is right?" in pages[0]
    assert "D. Option D4" in pages[0]
    assert "Answer key" not in pages[0]
    assert pages[1].startswith("Answer key")


def test_quiz_answer_key_letters_and_sources() -> None:
    """Each answer gives the right letter, the option, why, and the file and page."""
    key = _page_texts(build_quiz_pdf(_quiz(5), "Databases", CREATED))[-1].replace("\xa0", " ")
    for n, letter in zip(range(1, 6), "ABCDA"):
        assert f"{n}. {letter} — Option {letter}{n}" in key
        assert f"Your slides explain answer {n}." in key
    assert "(slides.pdf, p. 3)" in key


def test_long_quiz_keeps_the_key_last() -> None:
    """A 15-question quiz runs over pages, and the answer key still comes after every question."""
    pages = _page_texts(build_quiz_pdf(_quiz(15), "Databases", CREATED))
    key_page = next(i for i, text in enumerate(pages) if text.startswith("Answer key"))
    assert key_page >= 2
    assert all("15. Question 15" not in text for text in pages[key_page:])
    assert "15. C — Option C15" in "".join(pages[key_page:])
