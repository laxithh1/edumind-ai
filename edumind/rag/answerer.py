"""The "G" in RAG: answer a question from retrieved passages, with page citations."""

import re
from typing import Callable

from edumind import config
from edumind.models import Answer, Citation, LLMResponse, RetrievedChunk
from edumind.rag.demo_answers import demo_answer
from edumind.rag.llm import ask_llm
from edumind.rag.retriever import retrieve

NOT_FOUND_TEXT = "I couldn't find this in your sources. Try rephrasing, or upload a file that covers it."

SYSTEM_PROMPT = """You are EduMind, a study assistant. Answer the student's question using ONLY the numbered sources
below.
Rules:
1. End every sentence that uses a source with its number in square brackets, like [1] or [2][3].
2. Do not use any outside knowledge.
3. If the sources do not contain the answer, reply with exactly NOT_FOUND and nothing else.
4. Be clear and concise. Use short paragraphs or bullet points.
5. Answer in the same language as the question.

Sources:
{sources}"""

CITATION_PATTERN = re.compile(r"\[(\d+)\]")


def _sources_text(chunks: list[RetrievedChunk]) -> str:
    """Number the passages and label each with its file and page."""
    return "\n\n".join(
        f"[{i}] ({chunk.file_name}, p. {chunk.page_number})\n{chunk.text}"
        for i, chunk in enumerate(chunks, start=1)
    )


def _extract_citations(text: str, chunks: list[RetrievedChunk]) -> tuple[str, list[Citation]]:
    """Build citations from every valid [n] and remove any out-of-range [n] from the text."""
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
    return cleaned, list(citations.values())


def answer_question(
    user_id: int,
    notebook_id: int,
    question: str,
    source_ids: list[int] | None = None,
    history: list[dict] | None = None,
    llm: Callable[..., LLMResponse] = ask_llm,
    model: str | None = None,
) -> Answer:
    """Answer from the student's sources, or honestly say the answer isn't in them."""
    if config.demo_mode():
        return demo_answer(user_id, notebook_id, question, source_ids) or Answer(NOT_FOUND_TEXT, [], False)

    chunks = retrieve(user_id, notebook_id, question, source_ids=source_ids)
    if not chunks or chunks[0].score < config.MIN_SCORE:
        return Answer(NOT_FOUND_TEXT, [], False)

    system = SYSTEM_PROMPT.format(sources=_sources_text(chunks))
    reply = llm(system, [{"role": "user", "content": question}], model=model)
    if reply.text.strip().startswith("NOT_FOUND"):
        return Answer(NOT_FOUND_TEXT, [], False, reply.input_tokens, reply.output_tokens)

    text, citations = _extract_citations(reply.text, chunks)
    return Answer(text, citations, True, reply.input_tokens, reply.output_tokens)
