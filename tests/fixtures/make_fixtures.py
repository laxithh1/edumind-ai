"""Create the 4 test PDFs in tests/fixtures/. Every test relies on their exact content.

Run from the repo root:  python tests/fixtures/make_fixtures.py
"""

import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from edumind.errors import log_error, log_info  # noqa: E402

FIXTURES_DIR = Path(__file__).parent
FONT_SIZE = 12
LEFT = 72  # 1 inch margin, in points
TOP = 72
LINE_GAP = 20

# One (heading, sentence) pair per page.
SAMPLE_PAGES = [
    ("Introduction to Databases", "EduMind test document. Course: Database Systems 101."),
    ("Chapter 1: Data and Databases", "A database is an organized collection of data stored electronically."),
    ("Chapter 1 (continued)",
     "A DBMS (Database Management System) is software that creates and manages databases."),
    ("Chapter 2: The Relational Model",
     "In the relational model, data is organized into tables made of rows and columns."),
    ("Chapter 2 (continued)", "A primary key uniquely identifies each row in a table."),
    ("Chapter 2 (continued)", "A foreign key links a row in one table to a row in another table."),
    ("Chapter 3: SQL", "The SELECT statement is used to read data from a table."),
    ("Chapter 3 (continued)", "INSERT adds new rows, UPDATE changes existing rows, and DELETE removes rows."),
    ("Chapter 4: Normalization", "Normalization is the process of reducing data redundancy."),
    ("Chapter 4 (continued)", "First normal form (1NF) requires that every column holds a single, atomic value."),
    ("Chapter 5: Transactions", "ACID stands for Atomicity, Consistency, Isolation and Durability."),
    ("Summary", "Databases store data, SQL reads and changes it, and normalization keeps it clean."),
]

SECOND_PAGES = [
    ("Introduction to Networks", "EduMind test document. Course: Computer Networks 101."),
    ("IP Addresses", "An IP address identifies a device on a network."),
    ("TCP", "TCP provides reliable, ordered delivery of data between applications."),
]


def write_text_pdf(path: Path, pages: list[tuple[str, str]]) -> None:
    """Write an A4 PDF with the heading on the first line and the sentence on the next."""
    with fitz.open() as doc:
        for heading, sentence in pages:
            page = doc.new_page(width=fitz.paper_size("a4")[0], height=fitz.paper_size("a4")[1])
            # Each line is inserted whole, so no word is ever split across lines.
            page.insert_text((LEFT, TOP), heading, fontsize=FONT_SIZE)
            page.insert_text((LEFT, TOP + LINE_GAP), sentence, fontsize=FONT_SIZE)
        doc.save(path)


def write_scanned_pdf(path: Path) -> None:
    """Write a 1-page A4 PDF holding only a grey image, with no text at all."""
    with fitz.open() as doc:
        page = doc.new_page(width=fitz.paper_size("a4")[0], height=fitz.paper_size("a4")[1])
        grey = fitz.Pixmap(fitz.csGRAY, fitz.IRect(0, 0, 200, 100), False)
        grey.clear_with(160)
        page.insert_image(fitz.Rect(LEFT, TOP, LEFT + 400, TOP + 200), pixmap=grey)
        doc.save(path)


def write_not_a_pdf(path: Path) -> None:
    """Write a plain text file with a .pdf name."""
    path.write_text("This is not a PDF.", encoding="utf-8")


def make_all() -> None:
    """(Re)create all 4 fixture files, logging an error for any that fail."""
    jobs = [
        ("sample.pdf", lambda p: write_text_pdf(p, SAMPLE_PAGES)),
        ("second.pdf", lambda p: write_text_pdf(p, SECOND_PAGES)),
        ("scanned.pdf", write_scanned_pdf),
        ("not_a_pdf.pdf", write_not_a_pdf),
    ]
    for name, write in jobs:
        try:
            write(FIXTURES_DIR / name)
            log_info("make_fixtures", f"wrote {name}")
        except Exception as exc:  # noqa: BLE001 - report any failure and keep going
            log_error("make_fixtures", f"could not write {name}", exc)


if __name__ == "__main__":
    make_all()
