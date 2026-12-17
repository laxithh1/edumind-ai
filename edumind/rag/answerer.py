"""The "G" in RAG: answer a question from retrieved passages, with page citations."""

import re
from typing import Callable

from edumind import config
from edumind.db.chunks import get_chunks_for_sources
from edumind.errors import log_info
from edumind.models import Answer, Citation, LLMResponse, RetrievedChunk
from edumind.rag.highlighter import claim_sentences, pick_highlight, quoted_highlight, repeated_lines
from edumind.rag.llm import ask_llm
from edumind.rag.retriever import retrieve
from edumind.rag.spelling import correct_question, course_vocabulary
from edumind.rag.summarizer import ready_source_ids

NOT_FOUND_TEXT = "I couldn't find this in your sources. Try rephrasing, or upload a file that covers it."

SYSTEM_PROMPT = """You are EduMind, a friendly study assistant helping a student with their course. Below is an
outline of the student's course files and the numbered passages that best match their question.

How to answer:
1. When the passages answer the question, answer from them. When a sentence states a specific fact taken from a
   passage (a definition, a rule, a formula, a step, a number, an example), end it with that passage's number
   in square brackets, like [1] or [2][3]. Only use numbers from the passages list.
2. When the question is about the course but needs your judgement rather than a fact from the files (for
   example what the exam might focus on, which topics matter most, how to study, or where to start), give a
   genuinely helpful answer based on the outline and passages. Be honest that it is your judgement: you cannot
   know what the exam will contain, so never promise it, and suggest confirming with the instructor when it
   matters. These answers are a normal chat reply: no citations.
3. You may use general knowledge to explain an idea more simply or give an extra example, but say clearly when
   something goes beyond the files. Never invent facts about this specific course, such as dates, grading,
   or what the instructor said.
4. When the question has nothing to do with the files, say so briefly and naturally, in your own words, and
   mention what you can help with instead.
5. Reply in the same language as the question. Be clear and concise. Use short paragraphs or bullet points.
6. Talk to the student about "your files" or "your slides", never about "passages" or "the outline". Do not
   cite a passage just to say what the files don't contain.
7. The earlier messages are this chat so far. Use them to understand follow-up questions such as "explain
   that more simply" or "what about the second one?". Cite only the passages listed below: numbers in
   earlier answers no longer apply.
8. When your files do not contain the answer, so your main answer comes from general knowledge or you are
   turning down an off-topic question, put the tag {not_in_files} alone on the first line. The student never
   sees it. Do not add it when the files answer the question, or for judgement questions about the course.
9. Cite only when you answer a question about the subject itself with facts taught in the slides: what
   something is, how it works, a definition, a formula, a complexity, a step, an example. Questions about
   the course in general get a natural chat reply with NO citations and no quote lines, even when you
   mention its topics: for example "What can you tell me about the course?", "What is this course
   about?", "Is it easy?", "How should I study?", "What will the exam focus on?", "Thanks!". Never put
   a citation on every sentence by habit.
10. For every passage number you cited, add a line at the very end of your reply: {quote_tag} n] followed by
    the exact words from passage n that back up what you said, copied word for word on that one line (the
    shortest part that does; never the slide title or the page footer). Add one such line per supporting
    part (for a list, one line per item you used). The student never sees these lines.

Course outline (file, page: first lines of the page):
{outline}

Passages:
{sources}"""

NO_PASSAGES_TEXT = "(No passage closely matches this question.)"
# The AI starts its reply with this tag when the answer is not in the files. It is removed before showing.
NOT_IN_FILES_TAG = "[NOT_IN_FILES]"

CITATION_PATTERN = re.compile(r"\[(\d+)\]")
# Hidden lines at the end of a reply, "[QUOTE 2] exact words", say which words of passage 2 to highlight.
QUOTE_TAG = "[QUOTE"
QUOTE_PATTERN = re.compile(r"^\s*\[QUOTE\s+(\d+)\]\s*(.*?)\s*$")
QUOTE_START = re.compile(r"^\s*\[QUOTE\s+\d+\]", re.MULTILINE)


def _course_outline(chunks: list[dict]) -> str:
    """One short line per page (its first two lines, usually section and slide title) for the whole course."""
    lines = []
    seen_pages = set()
    for chunk in chunks:
        page = (chunk["file_name"], chunk["page_number"])
        top_lines = [line.strip() for line in chunk["text"].split("\n") if line.strip()][:2]
        first_line = " – ".join(top_lines)[: config.OUTLINE_LINE_CHARS]
        if page in seen_pages or not first_line:
            continue
        seen_pages.add(page)
        lines.append(f"{page[0]}, p. {page[1]}: {first_line}")
    outline = "\n".join(lines)
    if len(outline) > config.OUTLINE_MAX_CHARS:
        outline = outline[: config.OUTLINE_MAX_CHARS].rsplit("\n", 1)[0] + "\n(outline shortened)"
    return outline


def _sources_text(chunks: list[RetrievedChunk]) -> str:
    """Number the passages and label each with its file and page."""
    if not chunks:
        return NO_PASSAGES_TEXT
    return "\n\n".join(
        f"[{i}] ({chunk.file_name}, p. {chunk.page_number})\n{chunk.text}"
        for i, chunk in enumerate(chunks, start=1)
    )


def _split_quotes(text: str) -> tuple[str, dict[int, list[str]]]:
    """Take the hidden quote block off the end of the reply. Returns the clean text and the quotes per passage.

    Everything from the first [QUOTE n] line on is hidden. A quote may go on over more lines or use " / "
    between slide lines; each line or part becomes its own quote.
    """
    start = QUOTE_START.search(text)
    if not start:
        return text.strip(), {}
    quotes: dict[int, list[str]] = {}
    number = None
    for line in text[start.start():].splitlines():
        match = QUOTE_PATTERN.match(line)
        if match:
            number, line = int(match.group(1)), match.group(2)
        if number is not None:
            parts = [part.strip() for part in line.split(" / ") if part.strip()]
            quotes.setdefault(number, []).extend(parts)
    return text[: start.start()].strip(), quotes


def _extract_citations(
    text: str,
    chunks: list[RetrievedChunk],
    quotes: dict[int, list[str]] | None = None,
    skip: set[str] | None = None,
) -> tuple[str, list[Citation]]:
    """Build citations from every valid [n] and remove any out-of-range [n] from the text.

    Each citation's highlight is the AI's quote when it is really in the passage, else the closest lines.
    Lines in skip (footers, repeated titles) are never highlighted.
    """
    citations: dict[int, Citation] = {}

    def check(match: re.Match) -> str:
        """Keep a valid [n] and remember it; drop an invalid one."""
        number = int(match.group(1))
        if not 1 <= number <= len(chunks):
            return ""
        chunk = chunks[number - 1]
        citations.setdefault(number, Citation(number, chunk.file_name, chunk.page_number, chunk.text))
        return match.group(0)

    cleaned = CITATION_PATTERN.sub(check, text)
    for citation in citations.values():
        said = (quotes or {}).get(citation.number, [])
        claims = claim_sentences(cleaned, f"[{citation.number}]")
        citation.highlight = quoted_highlight(citation.text, said, skip) or pick_highlight(
            citation.text, said + claims, skip
        )
    return cleaned, list(citations.values())


def _memory_messages(history: list[dict] | None, question: str) -> list[dict]:
    """The last few chat messages plus the new question, in the user/assistant order the API needs."""
    messages: list[dict] = []
    for item in (history or [])[-config.CHAT_MEMORY_MESSAGES:]:
        text = item["content"]
        if item["role"] == "assistant":
            # Old citation numbers point to old passages, so they are removed.
            text = CITATION_PATTERN.sub("", text)[: config.CHAT_MEMORY_ANSWER_CHARS]
        if not messages and item["role"] != "user":
            continue  # the conversation sent to the AI must start with a question
        if messages and messages[-1]["role"] == item["role"]:
            messages[-1]["content"] += "\n\n" + text
        else:
            messages.append({"role": item["role"], "content": text})
    if messages and messages[-1]["role"] == "user":
        messages[-1]["content"] += "\n\n" + question
    else:
        messages.append({"role": "user", "content": question})
    return messages


def _retrieve_with_memory(
    user_id: int,
    notebook_id: int,
    question: str,
    source_ids: list[int] | None,
    history: list[dict] | None,
    vocabulary: dict[str, str] | None = None,
    first: list[RetrievedChunk] | None = None,
) -> list[RetrievedChunk]:
    """Search for the question, for its spelling-fixed version, and for the previous question plus this one,
    so typos and short follow-ups like "and its disadvantages?" still find the right pages. Best first.

    first is the search for the question itself, when it was already done."""
    chunks = first if first is not None else retrieve(user_id, notebook_id, question, source_ids=source_ids)
    chunks = list(chunks)
    fixed = correct_question(question, vocabulary or {})
    if fixed != question:
        log_info("answerer", f"spelling fixed for search: {fixed!r}")
        chunks += retrieve(user_id, notebook_id, fixed, source_ids=source_ids)
    earlier = [item["content"] for item in (history or []) if item["role"] == "user"]
    if earlier:
        chunks += retrieve(user_id, notebook_id, f"{earlier[-1]} {fixed}", source_ids=source_ids)
    best: dict[int, RetrievedChunk] = {}
    for chunk in chunks:
        if chunk.chunk_id not in best or chunk.score > best[chunk.chunk_id].score:
            best[chunk.chunk_id] = chunk
    return sorted(best.values(), key=lambda chunk: chunk.score, reverse=True)[: config.TOP_K]


def answer_question(
    user_id: int,
    notebook_id: int,
    question: str,
    source_ids: list[int] | None = None,
    history: list[dict] | None = None,
    llm: Callable[..., LLMResponse] = ask_llm,
    model: str | None = None,
) -> Answer:
    """Answer from the student's sources, reasoning carefully when the files don't say it directly.

    history is the chat so far (dicts with role and content, oldest first), so follow-ups make sense.
    """
    first = retrieve(user_id, notebook_id, question, source_ids=source_ids)
    if not first:
        return Answer(NOT_FOUND_TEXT, [], False)  # nothing indexed in this notebook yet
    ready_ids = ready_source_ids(user_id, notebook_id, source_ids, "answerer")
    all_chunks = get_chunks_for_sources(ready_ids)
    vocabulary = course_vocabulary(all_chunks)
    chunks = _retrieve_with_memory(user_id, notebook_id, question, source_ids, history, vocabulary, first)

    # Weak matches only add noise and wrong citations, so they are left out of the passages.
    passages = [chunk for chunk in chunks if chunk.score >= config.MIN_SCORE]
    outline = _course_outline(all_chunks)

    system = SYSTEM_PROMPT.format(
        outline=outline, sources=_sources_text(passages), not_in_files=NOT_IN_FILES_TAG, quote_tag=QUOTE_TAG
    )
    reply = llm(system, _memory_messages(history, question), model=model)
    found = NOT_IN_FILES_TAG not in reply.text
    text, quotes = _split_quotes(reply.text.replace(NOT_IN_FILES_TAG, ""))
    text, citations = _extract_citations(text, passages, quotes, repeated_lines(all_chunks))
    return Answer(text, citations, found, reply.input_tokens, reply.output_tokens)
