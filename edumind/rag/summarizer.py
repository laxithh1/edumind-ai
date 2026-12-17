"""Summaries of one source or the whole notebook, with page citations."""

import re
from typing import Callable

from edumind import config
from edumind.db.chunks import get_chunks_for_sources
from edumind.db.notebooks import get_notebook
from edumind.db.sources import list_sources
from edumind.errors import EduMindError
from edumind.models import Answer, Citation, LLMResponse
from edumind.rag import study_pdf
from edumind.rag.highlighter import claim_sentences, pick_highlight, repeated_lines
from edumind.rag.llm import ask_llm

SYSTEM_PROMPT = """You are EduMind, a study assistant. Write a study summary of the course material below.
Use ONLY the material given: never add facts that are not in it. Write in the same language as the material.

{style}

Markdown rules (the summary is turned into a PDF):
- Start with one line "# <topic of the material>".
- One "## <headline>" per main topic, in the order the material teaches them.
- Bullets start with "- ". Use **bold** only for key terms.
- No tables, no images, no code blocks, no horizontal lines.
- End each bullet or paragraph with where it came from, written exactly like (Lecture3.pdf, p. 12).

Length: {min_words} to {max_words} words, so the PDF is {pages} pages long."""

STYLES = {
    "short": """This is a SHORT summary for a quick review just before an exam.
- Under each headline, list only the main points as bullets.
- Each bullet is ONE short line: just the point, like a note on a flashcard.
- No explanations, no examples, no paragraphs, no introduction and no conclusion.""",
    "detailed": """This is a DETAILED summary for learning the topic properly.
- Under each headline, explain the topic in one or two short paragraphs, as a good teacher would.
- Give each important idea a line starting with "**Definition:**", in your own clear words.
- Add at least one line starting with "**Example:**" per headline, taken from the material when it has one.
- Finish with a "## Key terms" section: one bullet per term, written as "- **term**: one-line meaning (file, p. N)".""",
}
COMBINE_PREFIX = "Combine these partial summaries into one summary. Keep every citation exactly as written."
SHORTEN_PROMPT = """This summary makes a {pages}-page PDF, but it must be at most {max_pages} pages.
Rewrite it about {percent}% shorter: keep the same structure, the most important points and the
citations exactly as written, and follow all the rules above. Reply with only the new summary.

{summary}"""
CITATION_PATTERN = re.compile(r"\(([^()\n]+?\.pdf), p\. (\d+)\)")


def ready_source_ids(user_id: int, notebook_id: int, source_ids: list[int] | None, where: str) -> list[int]:
    """The ready sources to use, limited to source_ids if given. Raises if there are none."""
    get_notebook(user_id, notebook_id)
    sources = list_sources(user_id, notebook_id)
    if source_ids:
        known_ids = {source["id"] for source in sources}
        if any(source_id not in known_ids for source_id in source_ids):
            raise EduMindError("Source not found.", where)
    ready = [
        source["id"]
        for source in sources
        if source["status"] == "ready" and (not source_ids or source["id"] in source_ids)
    ]
    if not ready:
        raise EduMindError("Upload at least one ready source first.", where)
    return ready


def _page_blocks(chunks: list[dict]) -> list[str]:
    """One block of text per page: '(file_name, p. N)' followed by that page's text."""
    pages: dict[tuple[str, int], list[str]] = {}
    for chunk in chunks:
        pages.setdefault((chunk["file_name"], chunk["page_number"]), []).append(chunk["text"])
    return [f"({file_name}, p. {page})\n" + "\n".join(texts) for (file_name, page), texts in pages.items()]


def _split_into_parts(blocks: list[str], limit: int) -> list[str]:
    """Group page blocks into parts no longer than limit (one oversized page keeps its own part)."""
    parts: list[str] = []
    current = ""
    for block in blocks:
        if current and len(current) + len(block) + 2 > limit:
            parts.append(current)
            current = ""
        current = f"{current}\n\n{block}" if current else block
    if current:
        parts.append(current)
    return parts


def _build_citations(text: str, chunks: list[dict]) -> list[Citation]:
    """Unique citations in order of appearance, each with the first chunk text of its page.

    The highlight is picked from the whole page, matched against the bullets that cite it.
    """
    page_text: dict[tuple[str, int], str] = {}
    whole_page: dict[tuple[str, int], list[str]] = {}
    for chunk in chunks:
        key = (chunk["file_name"], chunk["page_number"])
        page_text.setdefault(key, chunk["text"])
        whole_page.setdefault(key, []).append(chunk["text"])
    skip = repeated_lines(chunks)
    citations: list[Citation] = []
    seen: set[tuple[str, int]] = set()
    for match in CITATION_PATTERN.finditer(text):
        key = (match.group(1), int(match.group(2)))
        if key not in seen:
            seen.add(key)
            claims = claim_sentences(text, match.group(0))
            highlight = pick_highlight("\n".join(whole_page.get(key, [])), claims, skip)
            citations.append(Citation(len(citations) + 1, key[0], key[1], page_text.get(key, ""), highlight))
    return citations


def summarize(
    user_id: int,
    notebook_id: int,
    source_ids: list[int] | None,
    length: str,
    llm: Callable[..., LLMResponse] = ask_llm,
    model: str | None = None,
) -> Answer:
    """Summarize the chosen ready sources as "short" (exam review) or "detailed" (learning) Markdown.

    Long material is summarized in parts, then combined. A summary whose PDF has too many pages is
    shortened once."""
    if length not in STYLES:
        raise EduMindError("Choose a short or detailed summary.", "summarizer")
    ready = ready_source_ids(user_id, notebook_id, source_ids, "summarizer")
    chunks = get_chunks_for_sources(ready)
    blocks = _page_blocks(chunks)
    material = "\n\n".join(blocks)
    min_words, max_words = config.SUMMARY_WORDS[length]
    min_pages, max_pages = config.SUMMARY_PAGES[length]
    system = SYSTEM_PROMPT.format(
        style=STYLES[length], min_words=min_words, max_words=max_words, pages=f"{min_pages}-{max_pages}"
    )
    max_tokens = config.SUMMARY_MAX_TOKENS[length]
    limit = config.SUMMARY_DIRECT_LIMIT_CHARS

    def call(content: str) -> LLMResponse:
        """One AI call with the summary rules. Thinking is off so the whole limit goes to the text."""
        return llm(system, [{"role": "user", "content": content}], max_tokens=max_tokens, model=model, think=False)

    if len(material) <= limit:
        replies = [call(material)]
        text = replies[0].text
    else:
        parts = _split_into_parts(blocks, limit)
        replies = [call(f"This is part {i} of {len(parts)}.\n\n{part}") for i, part in enumerate(parts, start=1)]
        replies.append(call(COMBINE_PREFIX + "\n\n" + "\n\n".join(reply.text for reply in replies)))
        text = replies[-1].text

    # The AI often writes more than asked, so measure the real PDF and shorten it once if needed.
    pages = study_pdf.page_count(study_pdf.build_summary_pdf(text, length, "Summary", ""))
    if pages > max_pages:
        percent = round(100 * (pages - max_pages + 0.5) / pages)
        replies.append(call(SHORTEN_PROMPT.format(pages=pages, max_pages=max_pages, percent=percent, summary=text)))
        text = replies[-1].text

    return Answer(
        text,
        _build_citations(text, chunks),
        True,
        sum(reply.input_tokens for reply in replies),
        sum(reply.output_tokens for reply in replies),
    )
