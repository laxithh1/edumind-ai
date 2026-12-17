"""Pick the few lines of a cited passage that really back up what the AI wrote, so only those are highlighted.

A passage is often a whole slide or half a page. Highlighting all of it hides the part that matters.
Best case, the AI quotes the words it used and they are checked against the passage (quoted_highlight).
Otherwise the passage is split into lines and the ones closest in meaning to the AI's text are kept.
"""

import re

from edumind import config
from edumind.rag.embedder import embed_texts

SENTENCE_ENDINGS = (".", "?", "!", ":", ";")
CITATION_MARK = re.compile(r"\[\d+\]|\([^()\n]+?\.pdf, p\. \d+\)")
MARKDOWN = re.compile(r"[*_`#>]+")


def _normal(text: str) -> str:
    """Lowercase text with single spaces, for comparing lines."""
    return " ".join(text.lower().split())


def repeated_lines(chunks: list[dict]) -> set[str]:
    """Lines that appear on many pages of the same file, such as footers and section titles (normalized).

    chunks are dicts with file_name, page_number and text, as get_chunks_for_sources returns them.
    """
    pages_with_line: dict[tuple[str, str], set[int]] = {}
    pages_per_file: dict[str, set[int]] = {}
    for chunk in chunks:
        pages_per_file.setdefault(chunk["file_name"], set()).add(chunk["page_number"])
        for line in chunk["text"].splitlines():
            if line.strip():
                pages_with_line.setdefault((chunk["file_name"], _normal(line)), set()).add(chunk["page_number"])
    repeated = set()
    for (file_name, line), pages in pages_with_line.items():
        needed = max(config.REPEATED_MIN_PAGES, config.REPEATED_LINE_SHARE * len(pages_per_file[file_name]))
        if len(pages) >= needed:
            repeated.add(line)
    return repeated


def passage_units(passage: str) -> list[str]:
    """The passage as lines, joining a line to the next one when the sentence clearly goes on.

    A line goes on when it has no sentence ending and the next line starts with a small letter.
    """
    units: list[str] = []
    for line in (line.strip() for line in passage.splitlines()):
        if not line:
            continue
        if units and not units[-1].endswith(SENTENCE_ENDINGS) and line[0].islower():
            units[-1] = f"{units[-1]} {line}"
        else:
            units.append(line)
    return [unit for unit in units if len(unit) >= config.HIGHLIGHT_MIN_CHARS]


def claim_sentences(text: str, marker: str) -> list[str]:
    """The sentences or bullets of text that contain marker (for example "[2]"), cleaned for comparing."""
    pieces = re.split(r"(?<=[.!?])\s+|\n+", text)
    return [
        MARKDOWN.sub("", CITATION_MARK.sub("", piece)).strip(" -•")
        for piece in pieces
        if marker in piece and CITATION_MARK.sub("", piece).strip(" -•*")
    ]


def quoted_highlight(passage: str, quotes: list[str], skip: set[str] | None = None) -> str:
    """The AI's quotes that really appear in the passage (spacing and case aside), one per line, as on the page.

    Returns "" when none of them is found word for word.
    """
    flat = " ".join(passage.split())
    found = []
    for quote in quotes[: config.HIGHLIGHT_MAX_QUOTES]:
        words = quote.strip().strip('"\'“”‘’').split()
        if len(" ".join(words)) < config.HIGHLIGHT_MIN_CHARS:
            continue
        match = re.search(r"\s+".join(re.escape(word) for word in words), flat, re.IGNORECASE)
        if match and _normal(match.group(0)) not in (skip or set()):
            found.append(match.group(0))
    return "\n".join(found)


def pick_highlight(passage: str, claims: list[str], skip: set[str] | None = None) -> str:
    """The lines of the passage that best match the claims, one per line, in page order.

    Keeps the best line and others that score almost as well. Returns "" when no line matches well
    enough (for example when the fact is shown in a picture), so nothing wrong gets highlighted.
    """
    units = [unit for unit in passage_units(passage) if _normal(unit) not in (skip or set())]
    claims = [claim for claim in claims if claim.strip()]
    if not units or not claims:
        return ""
    vectors = embed_texts(units + claims)
    scores = (vectors[: len(units)] @ vectors[len(units):].T).max(axis=1)
    best = float(scores.max())
    if best < config.HIGHLIGHT_MIN_SCORE:
        return ""
    ranked = sorted(range(len(units)), key=lambda i: -scores[i])
    floor = max(best - config.HIGHLIGHT_MARGIN, config.HIGHLIGHT_MIN_SCORE)
    keep = [i for i in ranked if scores[i] >= floor][: config.HIGHLIGHT_MAX_LINES]
    return "\n".join(units[i] for i in sorted(keep))
