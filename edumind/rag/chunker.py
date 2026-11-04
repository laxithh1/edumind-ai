"""Step two of the AI pipeline: cut page text into short, overlapping passages (chunks)."""

import sys

from edumind import config
from edumind.errors import EduMindError, log_info
from edumind.models import Chunk, PageText

SENTENCE_ENDS = (". ", "? ", "! ", "\n")


def find_cut(text: str, start: int, limit: int) -> int:
    """Where the piece starting at start should end: after a sentence end, else at a space."""
    window = text[start:limit + 1]  # +1 so a space right at the limit still counts
    best = max(window.rfind(end, 0, len(window)) for end in SENTENCE_ENDS)
    if best > 0:
        return start + best + 1  # keep the "." (or newline) in this piece
    space = window.rfind(" ")
    if space > 0:
        return start + space
    return limit  # one word longer than the whole chunk: cut it


def next_start(text: str, cut: int, overlap: int, prev_start: int) -> int:
    """Start about overlap characters before cut, moved forward to the start of a word."""
    start = max(cut - overlap, prev_start + 1)
    while start < cut and start > 0 and not text[start - 1].isspace():
        start += 1
    while start < len(text) and text[start].isspace():
        start += 1
    return start


def split_page(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split one page's text into pieces of at most chunk_size characters."""
    if len(text) <= chunk_size:
        return [text]
    pieces = []
    start = 0
    while start < len(text):
        if len(text) - start <= chunk_size:
            pieces.append(text[start:].strip())
            break
        cut = find_cut(text, start, start + chunk_size)
        pieces.append(text[start:cut].strip())
        start = next_start(text, cut, overlap, start)
    return [piece for piece in pieces if piece]


def chunk_pages(
    pages: list[PageText], source_id: int, chunk_size: int | None = None, overlap: int | None = None
) -> list[Chunk]:
    """Turn pages into chunks. A chunk never crosses pages; chunk_index counts across the source."""
    size = config.CHUNK_SIZE if chunk_size is None else chunk_size
    step_back = config.CHUNK_OVERLAP if overlap is None else overlap
    if step_back >= size:
        raise EduMindError("Chunk overlap must be smaller than chunk size.", "chunker")

    chunks: list[Chunk] = []
    for page in pages:
        if not page.text:
            continue
        for piece in split_page(page.text, size, step_back):
            chunks.append(Chunk(source_id=source_id, page_number=page.page_number,
                                chunk_index=len(chunks), text=piece))
    return chunks


if __name__ == "__main__":
    # Try it:  python -m edumind.rag.chunker tests/fixtures/sample.pdf
    from edumind.rag.pdf_reader import extract_pages

    try:
        result = chunk_pages(extract_pages(sys.argv[1]), source_id=1)
    except EduMindError:
        sys.exit(1)  # the error line was already printed when it was raised
    log_info("chunker", f"{len(result)} chunks")
    for chunk in result[:3]:
        log_info("chunker", f"page {chunk.page_number}, index {chunk.chunk_index}: {chunk.text!r}")
