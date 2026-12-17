"""Turn a summary (simple Markdown) or a quiz into a PDF the student can download and study from."""

import html
import io
import re

import fitz

from edumind import config
from edumind.models import QuizQuestion

PAGE_MARGIN = 54  # points (3/4 inch) on every side
FOOTER_Y = 24  # points from the bottom of the page to the page number line

PURPOSES = {
    "short": "Short summary · quick review before an exam",
    "detailed": "Detailed summary · for learning the topic properly",
}

CSS = """
* { font-family: sans-serif; }
body { font-size: 10.5pt; line-height: 1.45; color: #1f2333; }
.meta { font-size: 9pt; color: #6b6f85; margin: 0 0 14pt 0; }
h1 { font-size: 20pt; color: #2a2475; margin: 0 0 4pt 0; }
h2 { font-size: 13.5pt; color: #3b34a8; margin: 14pt 0 5pt 0; }
h3 { font-size: 11.5pt; color: #1f2333; margin: 10pt 0 4pt 0; }
p { margin: 0 0 6pt 0; }
ul, ol { margin: 0 0 6pt 0; }
li { margin: 0 0 3pt 0; }
.cite { font-size: 8pt; color: #8a8ea3; }
.question { margin: 12pt 0 4pt 0; font-weight: bold; }
.option { margin: 0 0 3pt 18pt; }
.answer { margin: 9pt 0 2pt 0; }
.why { margin: 0 0 2pt 18pt; color: #4a4e63; }
"""
OPTION_LETTERS = "ABCD"

CITATION = re.compile(r"\s*\(([^()\n]+?\.pdf), p\. (\d+)\)")
SHORT_CITATION = re.compile(r"\s*\(p\. (\d+)\)")
BOLD = re.compile(r"\*\*(.+?)\*\*")
ITALIC = re.compile(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])")
BULLET = re.compile(r"^\s*[-*•]\s+(.*)")
NUMBERED = re.compile(r"^\s*\d+[.)]\s+(.*)")
HEADING = re.compile(r"^(#{1,6})\s+(.*)")


def _inline(text: str) -> str:
    """One line of Markdown text as safe HTML: bold, italic and small grey citations."""
    text = html.escape(text.strip(), quote=False)
    text = BOLD.sub(r"<b>\1</b>", text)
    text = ITALIC.sub(r"<i>\1</i>", text)
    text = CITATION.sub(r' <span class="cite">(\1, p.&#160;\2)</span>', text)
    return SHORT_CITATION.sub(r' <span class="cite">(p.&#160;\1)</span>', text)


def markdown_to_html(markdown: str) -> str:
    """Convert the small Markdown the summarizer writes (headings, bullets, paragraphs) to HTML."""
    parts: list[str] = []
    open_list = ""  # "ul", "ol" or "" when no list is open
    paragraph: list[str] = []

    def close_paragraph() -> None:
        """Write the lines collected so far as one paragraph."""
        if paragraph:
            parts.append("<p>" + " ".join(_inline(line) for line in paragraph) + "</p>")
            paragraph.clear()

    def set_list(kind: str) -> None:
        """Open a list of this kind ("ul", "ol") or close the open one ("")."""
        nonlocal open_list
        if open_list != kind:
            if open_list:
                parts.append(f"</{open_list}>")
            if kind:
                parts.append(f"<{kind}>")
            open_list = kind

    for line in markdown.splitlines():
        heading, bullet, numbered = HEADING.match(line), BULLET.match(line), NUMBERED.match(line)
        if not line.strip() or re.fullmatch(r"\s*([-*_])\1{2,}\s*", line):  # blank or --- line
            close_paragraph()
            set_list("")
        elif heading:
            close_paragraph()
            set_list("")
            level = min(len(heading.group(1)), 3)
            title = SHORT_CITATION.sub("", CITATION.sub("", heading.group(2)))  # no citations in headings
            parts.append(f"<h{level}>{_inline(title)}</h{level}>")
        elif bullet or numbered:
            close_paragraph()
            set_list("ul" if bullet else "ol")
            parts.append(f"<li>{_inline((bullet or numbered).group(1))}</li>")
        else:
            set_list("")
            paragraph.append(line)
    close_paragraph()
    set_list("")
    return "\n".join(parts)


def _add_page_numbers(pdf_bytes: bytes) -> bytes:
    """Write 'EduMind AI · page X of Y' at the bottom of every page."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    try:
        for index, page in enumerate(doc, start=1):
            label = f"EduMind AI  ·  page {index} of {doc.page_count}"
            width = fitz.get_text_length(label, fontname="helv", fontsize=8)
            point = fitz.Point((page.rect.width - width) / 2, page.rect.height - FOOTER_Y)
            page.insert_text(point, label, fontname="helv", fontsize=8, color=(0.54, 0.56, 0.64))
        return doc.tobytes(garbage=3, deflate=True)
    finally:
        doc.close()


def build_summary_pdf(markdown: str, length: str, notebook_name: str, created_at: str) -> bytes:
    """The summary as an A4 PDF: title, a line saying what it is for, then the content.

    When every citation is from one file, the file is named once at the top and citations become (p. N).
    """
    if not markdown.lstrip().startswith("# "):
        markdown = f"# {notebook_name}\n\n{markdown}"
    meta = f"{PURPOSES.get(length, 'Summary')} · {notebook_name} · {created_at[:10]}"
    files = sorted({match.group(1) for match in CITATION.finditer(markdown)})
    if len(files) == 1:
        markdown = CITATION.sub(r" (p. \2)", markdown)
        meta += f"\nSource: {files[0]}"
    title, _, body = markdown.lstrip().partition("\n")
    title = SHORT_CITATION.sub("", CITATION.sub("", title[2:]))
    return _render_pdf([_heading_html(_inline(title), meta) + markdown_to_html(body)])


def _heading_html(title_html: str, meta: str) -> str:
    """The big title and the small grey line under it (a line break in meta starts a new line)."""
    meta_html = html.escape(meta, quote=False).replace("\n", "<br/>")
    return f'<h1>{title_html}</h1><p class="meta">{meta_html}</p>'


def _render_pdf(sections: list[str]) -> bytes:
    """Lay out HTML sections on A4 pages, each section starting on a new page, then number the pages."""
    buffer = io.BytesIO()
    writer = fitz.DocumentWriter(buffer)
    page_rect = fitz.paper_rect(config.SUMMARY_PDF_PAPER)
    content_rect = page_rect + (PAGE_MARGIN, PAGE_MARGIN, -PAGE_MARGIN, -PAGE_MARGIN)
    for section in sections:
        story = fitz.Story(html=section, user_css=CSS)
        more = True
        while more:
            device = writer.begin_page(page_rect)
            more, _ = story.place(content_rect)
            story.draw(device)
            writer.end_page()
    writer.close()
    return _add_page_numbers(buffer.getvalue())


def build_quiz_pdf(questions: list[QuizQuestion], notebook_name: str, created_at: str) -> bytes:
    """A printable quiz: the questions with options A-D, then the answer key on its own page."""
    count = len(questions)
    meta = f"{count} questions · {notebook_name} · {created_at[:10]}\nThe answer key is on the last page."
    question_html = []
    key_html = []
    for number, question in enumerate(questions, start=1):
        question_html.append(f'<p class="question">{number}. {_inline(question.question)}</p>')
        question_html += [
            f'<p class="option">{letter}. {_inline(option)}</p>'
            for letter, option in zip(OPTION_LETTERS, question.options)
        ]
        letter = OPTION_LETTERS[question.correct_index]
        source = ""
        if question.citation:
            source = f' <span class="cite">({html.escape(question.citation.file_name)}, p.&#160;{question.citation.page_number})</span>'
        key_html.append(
            f'<p class="answer"><b>{number}. {letter}</b> — {_inline(question.options[question.correct_index])}</p>'
            f'<p class="why">{_inline(question.explanation)}{source}</p>'
        )
    return _render_pdf([
        _heading_html(f"Quiz: {html.escape(notebook_name)}", meta) + "".join(question_html),
        _heading_html("Answer key", "Check your answers. Each one says why, and where it is in your files.")
        + "".join(key_html),
    ])


def page_count(pdf_bytes: bytes) -> int:
    """How many pages a PDF has."""
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        return doc.page_count
