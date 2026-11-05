"""PRESENTATION MOCK, demo-mock branch only: pre-written chat, summary and quiz so they run without Claude.

The text is hardcoded. Each citation is checked against the PDF uploaded to the notebook:
its sentence must really be on that page, and that sentence is what the PDF viewer highlights.
Delete this file when a real API key is available.
"""

import re

from edumind.db.chunks import get_chunks_for_sources
from edumind.db.sources import list_sources
from edumind.errors import EduMindError
from edumind.models import Answer, Citation, QuizQuestion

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

# The key sentence of each page of the demo PDF. Summaries and quizzes cite and highlight these.
PAGE_FACTS = {
    2: "A database is an organized collection of data stored electronically.",
    3: "A DBMS (Database Management System) is software that creates and manages databases.",
    4: "In the relational model, data is organized into tables made of rows and columns.",
    5: "A primary key uniquely identifies each row in a table.",
    6: "A foreign key links a row in one table to a row in another table.",
    7: "The SELECT statement is used to read data from a table.",
    8: "INSERT adds new rows, UPDATE changes existing rows, and DELETE removes rows.",
    9: "Normalization is the process of reducing data redundancy.",
    10: "First normal form (1NF) requires that every column holds a single, atomic value.",
    11: "ACID stands for Atomicity, Consistency, Isolation and Durability.",
    12: "Databases store data, SQL reads and changes it, and normalization keeps it clean.",
}

DEMO_SUMMARIES = {
    "short": """# Databases: key ideas

## Basics
- A database is an organized collection of data stored electronically (sample.pdf, p. 2)
- In the relational model, data sits in tables of rows and columns (sample.pdf, p. 4)

## Keys and SQL
- A primary key uniquely identifies each row (sample.pdf, p. 5)
- SELECT reads data from a table (sample.pdf, p. 7)

## Good design
- Normalization reduces data redundancy (sample.pdf, p. 9)
- ACID stands for Atomicity, Consistency, Isolation and Durability (sample.pdf, p. 11)
""",
    "detailed": """# Databases: full revision notes

## What a database is
- A database is an organized collection of data stored electronically (sample.pdf, p. 2)
- A DBMS (Database Management System) is the software that creates and manages databases (sample.pdf, p. 3)

## The relational model
- Data is organized into tables made of rows and columns (sample.pdf, p. 4)
- A primary key uniquely identifies each row in a table (sample.pdf, p. 5)
- A foreign key links a row in one table to a row in another table (sample.pdf, p. 6)

## SQL
- The SELECT statement reads data from a table (sample.pdf, p. 7)
- INSERT adds new rows, UPDATE changes existing rows, and DELETE removes rows (sample.pdf, p. 8)

## Normalization
- Normalization is the process of reducing data redundancy (sample.pdf, p. 9)
- First normal form (1NF) requires every column to hold a single, atomic value (sample.pdf, p. 10)

## Transactions
- ACID stands for Atomicity, Consistency, Isolation and Durability (sample.pdf, p. 11)

## The big picture
- Databases store data, SQL reads and changes it, and normalization keeps it clean (sample.pdf, p. 12)
""",
}

# Each entry: question, 4 options, index of the correct option, explanation, page it comes from.
DEMO_QUIZ = (
    ("What is a database?",
     ["A program that draws charts", "An organized collection of data stored electronically",
      "A single spreadsheet cell", "A type of computer network"],
     1, "The notes define a database as an organized collection of data stored electronically.", 2),
    ("What uniquely identifies each row in a table?",
     ["A foreign key", "A column heading", "A primary key", "The table name"],
     2, "A primary key uniquely identifies each row in a table.", 5),
    ("Which statement is used to read data from a table?",
     ["SELECT", "INSERT", "UPDATE", "DELETE"],
     0, "The SELECT statement is used to read data from a table.", 7),
    ("What is the purpose of normalization?",
     ["Making tables larger", "Encrypting the data", "Backing up the data", "Reducing data redundancy"],
     3, "Normalization is the process of reducing data redundancy.", 9),
    ("In ACID, what does the A stand for?",
     ["Availability", "Atomicity", "Accuracy", "Authorization"],
     1, "ACID stands for Atomicity, Consistency, Isolation and Durability.", 11),
    ("What does a DBMS do?",
     ["It creates and manages databases", "It only prints reports",
      "It connects computers to the internet", "It replaces the operating system"],
     0, "A DBMS is software that creates and manages databases.", 3),
    ("In the relational model, how is data organized?",
     ["In folders of text files", "In a single long list", "In tables made of rows and columns", "In pages of a PDF"],
     2, "In the relational model, data is organized into tables made of rows and columns.", 4),
    ("What does a foreign key do?",
     ["Translates a table", "Links a row in one table to a row in another table",
      "Deletes duplicate rows", "Locks a table"],
     1, "A foreign key links a row in one table to a row in another table.", 6),
    ("Which statement adds new rows?",
     ["SELECT", "UPDATE", "DELETE", "INSERT"],
     3, "INSERT adds new rows.", 8),
    ("What does first normal form (1NF) require?",
     ["Every table has exactly one row", "Every column holds a single, atomic value",
      "Every value is a number", "Every table has a foreign key"],
     1, "First normal form requires that every column holds a single, atomic value.", 10),
    ("In ACID, what does the I stand for?",
     ["Isolation", "Integrity", "Indexing", "Insertion"],
     0, "ACID stands for Atomicity, Consistency, Isolation and Durability.", 11),
    ("Which statement changes existing rows?",
     ["INSERT", "SELECT", "UPDATE", "DELETE"],
     2, "UPDATE changes existing rows.", 8),
    ("What does DBMS stand for?",
     ["Data Backup and Migration Software", "Digital Business Management Suite",
      "Database Monitoring Service", "Database Management System"],
     3, "DBMS stands for Database Management System.", 3),
    ("In ACID, what does the D stand for?",
     ["Distribution", "Durability", "Deletion", "Dependency"],
     1, "ACID stands for Atomicity, Consistency, Isolation and Durability.", 11),
    ("According to the summary, what keeps data clean?",
     ["Normalization", "A faster computer", "Deleting old rows", "A longer password"],
     0, "Databases store data, SQL reads and changes it, and normalization keeps it clean.", 12),
)


def _squeeze(text: str) -> str:
    """The text with every run of spaces and line breaks made a single space."""
    return " ".join(text.split())


def _demo_chunks(user_id: int, notebook_id: int, source_ids: list[int] | None) -> list[dict]:
    """The chunks of the demo PDF, if it is ready and among the chosen sources."""
    sources = [
        source["id"]
        for source in list_sources(user_id, notebook_id)
        if source["status"] == "ready"
        and source["file_name"] == DEMO_FILE
        and (not source_ids or source["id"] in source_ids)
    ]
    return get_chunks_for_sources(sources)


def _on_page(chunks: list[dict], page: int, sentence: str) -> bool:
    """True if the uploaded PDF really has this sentence on this page."""
    return any(chunk["page_number"] == page and sentence in _squeeze(chunk["text"]) for chunk in chunks)


def _checked_citation(chunks: list[dict], number: int, page: int, where: str) -> Citation:
    """A citation for a page's key sentence. Raises if the uploaded PDF doesn't have that sentence."""
    sentence = PAGE_FACTS[page]
    if not _on_page(chunks, page, sentence):
        raise EduMindError(f"Demo mode only works with the demo {DEMO_FILE}. Upload it and try again.", where)
    return Citation(number, DEMO_FILE, page, sentence)


def demo_answer(user_id: int, notebook_id: int, question: str, source_ids: list[int] | None = None) -> Answer | None:
    """The pre-written answer for a known question. None means it isn't in the notebook's PDFs."""
    chunks = _demo_chunks(user_id, notebook_id, source_ids)

    def is_on_page(page: int, sentence: str) -> bool:
        """True if the uploaded PDF really has this sentence on this page."""
        return _on_page(chunks, page, sentence)

    for pattern, text, cited in DEMO_ANSWERS:
        if re.search(pattern, question.lower()) and all(is_on_page(page, sentence) for page, sentence in cited):
            citations = [
                Citation(number, DEMO_FILE, page, sentence)
                for number, (page, sentence) in enumerate(cited, start=1)
            ]
            return Answer(text, citations, True)
    return None


def demo_summary(user_id: int, notebook_id: int, source_ids: list[int] | None, length: str) -> Answer:
    """The pre-written summary of the demo PDF. Raises if the demo PDF isn't among the chosen sources."""
    chunks = _demo_chunks(user_id, notebook_id, source_ids)
    text = DEMO_SUMMARIES[length]
    pages = dict.fromkeys(int(page) for page in re.findall(r"p\. (\d+)\)", text))  # unique, in order
    citations = [_checked_citation(chunks, number, page, "summarizer") for number, page in enumerate(pages, start=1)]
    return Answer(text, citations, True)


def demo_quiz(user_id: int, notebook_id: int, source_ids: list[int] | None, num_questions: int) -> list[QuizQuestion]:
    """The first num_questions pre-written questions. Raises if the demo PDF isn't among the chosen sources."""
    chunks = _demo_chunks(user_id, notebook_id, source_ids)
    return [
        QuizQuestion(question, list(options), correct, why, _checked_citation(chunks, 1, page, "quiz"))
        for question, options, correct, why, page in DEMO_QUIZ[:num_questions]
    ]
