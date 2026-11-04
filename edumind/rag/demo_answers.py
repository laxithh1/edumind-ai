"""PRESENTATION MOCK, demo-mock branch only: pre-written answers so the chat runs without Claude.

The answer text is hardcoded, but each citation is built from the real passage of the PDF
uploaded to the notebook. Delete this file when a real API key is available.
"""

import re

from edumind.db.chunks import get_chunks_for_sources
from edumind.db.sources import list_sources
from edumind.models import Answer, Citation

DEMO_FILE = "sample.pdf"

# Each entry: a pattern the question must match, the answer, and the page behind each [n].
DEMO_ANSWERS = (
    (
        r"\bwhat(’s|'s| is| are)( a| an)? (database|databases|dbms)\b|\bdefine (a )?database\b",
        "A database is an organized collection of data stored electronically [1]. "
        "It is created and managed by software called a DBMS (Database Management System) [2].",
        (2, 3),
    ),
    (
        r"\bprimary key\b|\bforeign key\b|\buniquely identif",
        "A primary key uniquely identifies each row in a table [1]. "
        "A foreign key links a row in one table to a row in another table [2].",
        (5, 6),
    ),
    (
        r"\bsql\b|\bselect\b|\binsert\b",
        "SQL uses these statements to work with data:\n\n"
        "- **SELECT** reads data from a table [1].\n"
        "- **INSERT** adds new rows [2].\n"
        "- **UPDATE** changes existing rows [2].\n"
        "- **DELETE** removes rows [2].",
        (7, 8),
    ),
    (
        r"\bnormali[sz]ation\b|\bnormal form\b|\b1nf\b",
        "Normalization is the process of reducing data redundancy [1]. "
        "First normal form (1NF) requires that every column holds a single, atomic value [2].",
        (9, 10),
    ),
    (
        r"\bacid\b",
        "ACID stands for Atomicity, Consistency, Isolation and Durability [1].",
        (11,),
    ),
)


def demo_answer(user_id: int, notebook_id: int, question: str, source_ids: list[int] | None = None) -> Answer | None:
    """The pre-written answer for a known question. None means it isn't in the notebook's PDFs."""
    sources = [
        source["id"]
        for source in list_sources(user_id, notebook_id)
        if source["status"] == "ready"
        and source["file_name"] == DEMO_FILE
        and (not source_ids or source["id"] in source_ids)
    ]
    first_chunk_of_page: dict[int, str] = {}
    for chunk in get_chunks_for_sources(sources):
        first_chunk_of_page.setdefault(chunk["page_number"], chunk["text"])

    for pattern, text, pages in DEMO_ANSWERS:
        if re.search(pattern, question.lower()) and all(page in first_chunk_of_page for page in pages):
            citations = [
                Citation(number, DEMO_FILE, page, first_chunk_of_page[page])
                for number, page in enumerate(pages, start=1)
            ]
            return Answer(text, citations, True)
    return None
