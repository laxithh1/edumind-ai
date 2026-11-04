"""PRESENTATION MOCK, demo-mock branch only: pre-written answers so the chat runs without Claude.

The answer text is hardcoded. Each citation is checked against the PDF uploaded to the notebook:
its sentence must really be on that page, and that sentence is what the PDF viewer highlights.
Delete this file when a real API key is available.
"""

import re

from edumind.db.chunks import get_chunks_for_sources
from edumind.db.sources import list_sources
from edumind.models import Answer, Citation

DEMO_FILE = "sample.pdf"

# Each entry: a pattern the question must match, the answer, and the (page, sentence) behind each [n].
DEMO_ANSWERS = (
    (
        r"\bwhat(’s|'s| is| are)( a| an)? (database|databases|dbms)\b|\bdefine (a )?database\b",
        "A database is an organized collection of data stored electronically [1]. "
        "It is created and managed by software called a DBMS (Database Management System) [2].",
        (
            (2, "A database is an organized collection of data stored electronically."),
            (3, "A DBMS (Database Management System) is software that creates and manages databases."),
        ),
    ),
    (
        r"\bprimary key\b|\bforeign key\b|\buniquely identif",
        "A primary key uniquely identifies each row in a table [1]. "
        "A foreign key links a row in one table to a row in another table [2].",
        (
            (5, "A primary key uniquely identifies each row in a table."),
            (6, "A foreign key links a row in one table to a row in another table."),
        ),
    ),
    (
        r"\bsql\b|\bselect\b|\binsert\b",
        "SQL uses these statements to work with data:\n\n"
        "- **SELECT** reads data from a table [1].\n"
        "- **INSERT** adds new rows [2].\n"
        "- **UPDATE** changes existing rows [2].\n"
        "- **DELETE** removes rows [2].",
        (
            (7, "The SELECT statement is used to read data from a table."),
            (8, "INSERT adds new rows, UPDATE changes existing rows, and DELETE removes rows."),
        ),
    ),
    (
        r"\bnormali[sz]ation\b|\bnormal form\b|\b1nf\b",
        "Normalization is the process of reducing data redundancy [1]. "
        "First normal form (1NF) requires that every column holds a single, atomic value [2].",
        (
            (9, "Normalization is the process of reducing data redundancy."),
            (10, "First normal form (1NF) requires that every column holds a single, atomic value."),
        ),
    ),
    (
        r"\bacid\b",
        "ACID stands for Atomicity, Consistency, Isolation and Durability [1].",
        ((11, "ACID stands for Atomicity, Consistency, Isolation and Durability."),),
    ),
)


def _squeeze(text: str) -> str:
    """The text with every run of spaces and line breaks made a single space."""
    return " ".join(text.split())


def demo_answer(user_id: int, notebook_id: int, question: str, source_ids: list[int] | None = None) -> Answer | None:
    """The pre-written answer for a known question. None means it isn't in the notebook's PDFs."""
    sources = [
        source["id"]
        for source in list_sources(user_id, notebook_id)
        if source["status"] == "ready"
        and source["file_name"] == DEMO_FILE
        and (not source_ids or source["id"] in source_ids)
    ]
    chunks = get_chunks_for_sources(sources)

    def is_on_page(page: int, sentence: str) -> bool:
        """True if the uploaded PDF really has this sentence on this page."""
        return any(chunk["page_number"] == page and sentence in _squeeze(chunk["text"]) for chunk in chunks)

    for pattern, text, cited in DEMO_ANSWERS:
        if re.search(pattern, question.lower()) and all(is_on_page(page, sentence) for page, sentence in cited):
            citations = [
                Citation(number, DEMO_FILE, page, sentence)
                for number, (page, sentence) in enumerate(cited, start=1)
            ]
            return Answer(text, citations, True)
    return None
