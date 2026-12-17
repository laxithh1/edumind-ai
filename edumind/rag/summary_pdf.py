"""Turn a summary (simple Markdown) into a PDF the student can download and study from."""

import html
import io
import re

import fitz

from edumind import config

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
"""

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
    page_html = (
        f"<h1>{_inline(title)}</h1>"
        f'<p class="meta">{html.escape(meta, quote=False).replace(chr(10), "<br/>")}</p>'
        + markdown_to_html(body)
    )

    buffer = io.BytesIO()
    writer = fitz.DocumentWriter(buffer)
    story = fitz.Story(html=page_html, user_css=CSS)
    page_rect = fitz.paper_rect(config.SUMMARY_PDF_PAPER)
    content_rect = page_rect + (PAGE_MARGIN, PAGE_MARGIN, -PAGE_MARGIN, -PAGE_MARGIN)
    more = True
    while more:
        device = writer.begin_page(page_rect)
        more, _ = story.place(content_rect)
        story.draw(device)
        writer.end_page()
    writer.close()
    return _add_page_numbers(buffer.getvalue())


def page_count(pdf_bytes: bytes) -> int:
    """How many pages a PDF has."""
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        return doc.page_count
