"""Build sample_data/edumind_sample.db: the real tables filled with mock data for testing.

The file is committed so everyone can open it (DB Browser for SQLite, or the VS Code
"SQLite Viewer" extension) and see what the database looks like. The app never writes to it.

Every demo account logs in with the password  Demo1234  (copy the file to data/edumind.db
to try it in the app). The data also holds edge cases on purpose: a user with no notebooks,
an empty notebook, and files that are still processing, failed, or have no text.

Run from the repo root after schema.sql changes:  python scripts/make_sample_db.py
"""

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from edumind import config  # noqa: E402
from edumind.db.connection import SCHEMA_PATH  # noqa: E402


def at(day: int, hour: int, minute: int = 0) -> str:
    """Fixed UTC time on a day in October 2026, so rebuilding gives the same rows."""
    return f"2026-10-{day:02d}T{hour:02d}:{minute:02d}:00+00:00"


def cite(*refs: tuple[int, str, int]) -> str:
    """Citations as stored in the database: a JSON list of source id, file name and page."""
    return json.dumps([{"source_id": s, "file_name": f, "page": p} for s, f, p in refs])


# bcrypt hash of "Demo1234". Made once and pasted here so the file stays the same on rebuild.
DEMO_HASH = "$2b$12$zIwsaKu54LlGZc0tT7HXWukNVJOkQK5QkPN92XduyiHCKtZTosdxC"

# (id, first_name, email, created_at)
USERS = [
    (1, "Ayse", "ayse@example.com", at(1, 9)),
    (2, "Mehmet", "mehmet@example.com", at(2, 14)),
    (3, "Zeynep", "zeynep@example.com", at(5, 10)),
    (4, "Çağla", "cagla@example.com", at(9, 18)),  # Turkish letters in the name
    (5, "Emre", "emre@example.com", at(20, 11)),  # signed up, has no notebooks yet
]

# (id, user_id, name, created_at, updated_at)
NOTEBOOKS = [
    (1, 1, "Biology 101", at(1, 10), at(24, 16)),
    (2, 1, "Database Systems", at(3, 9), at(27, 20)),
    (3, 2, "Physics", at(2, 15), at(18, 12)),
    (4, 2, "Linear Algebra", at(6, 8), at(6, 8)),  # empty: no files yet
    (5, 3, "Operating Systems", at(5, 11), at(26, 22)),
    (6, 3, "Software Engineering", at(8, 13), at(25, 10)),
    (7, 4, "Turkish History", at(9, 19), at(23, 17)),
]

# (id, notebook_id, user_id, file_name, page_count, status, error_message, created_at)
SOURCES = [
    (1, 1, 1, "cell_biology.pdf", 12, "ready", None, at(1, 10, 5)),
    (2, 1, 1, "genetics_lecture.pdf", 18, "ready", None, at(12, 9)),
    (3, 2, 1, "sql_basics.pdf", 8, "ready", None, at(3, 9, 10)),
    (4, 2, 1, "normalization.pdf", 14, "ready", None, at(15, 11)),
    (5, 2, 1, "scanned_notes.pdf", 3, "no_text", None, at(16, 8)),
    (6, 3, 2, "broken.pdf", 0, "failed", "The file is not a valid PDF.", at(2, 15, 30)),
    (7, 3, 2, "newton_laws.pdf", 10, "ready", None, at(4, 13)),
    (8, 5, 3, "processes_and_threads.pdf", 22, "ready", None, at(5, 11, 20)),
    (9, 5, 3, "memory_management.pdf", 16, "ready", None, at(19, 14)),
    (10, 5, 3, "week9_slides.pdf", 0, "processing", None, at(28, 8)),
    (11, 6, 3, "agile_and_scrum.pdf", 9, "ready", None, at(8, 13, 15)),
    (12, 7, 4, "ottoman_empire.pdf", 25, "ready", None, at(9, 19, 30)),
]

# (source_id, page_number, text). chunk_index counts up per source; notebook comes from the source.
CHUNK_TEXTS = [
    (1, 1, "The cell is the basic unit of life. All living things are made of one or more cells."),
    (1, 2, "Mitochondria produce most of the cell's energy in the form of ATP through cellular respiration."),
    (1, 4, "The cell membrane is a phospholipid bilayer that controls what enters and leaves the cell."),
    (1, 7, "Ribosomes build proteins by reading messenger RNA and joining amino acids in order."),
    (2, 1, "DNA is a double helix made of nucleotides: adenine, thymine, guanine and cytosine."),
    (2, 5, "A gene is a section of DNA that holds the instructions for making one protein."),
    (2, 11, "Dominant alleles hide the effect of recessive alleles in a heterozygous individual."),
    (3, 1, "A primary key uniquely identifies each row in a table and can never be NULL."),
    (3, 3, "A foreign key links a row to a row in another table and protects referential integrity."),
    (3, 6, "SELECT reads rows, INSERT adds rows, UPDATE changes rows and DELETE removes rows."),
    (4, 2, "First normal form (1NF) requires every column to hold a single, atomic value."),
    (4, 6, "Second normal form (2NF) removes partial dependencies on part of a composite key."),
    (4, 9, "Third normal form (3NF) removes transitive dependencies between non-key columns."),
    (7, 1, "Newton's first law: an object stays at rest or in uniform motion unless a net force acts on it."),
    (7, 3, "Newton's second law: force equals mass times acceleration, F = m a."),
    (7, 5, "Newton's third law: every action has an equal and opposite reaction."),
    (8, 2, "A process is a program in execution with its own address space."),
    (8, 4, "Threads in the same process share memory but each has its own stack and registers."),
    (8, 9, "A context switch saves the state of one process and loads the state of another."),
    (8, 15, "A deadlock needs four conditions: mutual exclusion, hold and wait, no preemption, circular wait."),
    (9, 3, "Paging splits memory into fixed-size pages so a process need not be stored contiguously."),
    (9, 8, "A page fault happens when a program uses a page that is not currently in RAM."),
    (11, 1, "Scrum works in short sprints, usually two weeks, ending with a review and a retrospective."),
    (11, 4, "The product owner orders the backlog; the team decides how much work fits in a sprint."),
    (12, 2, "The Ottoman Empire was founded around 1299 by Osman I in northwestern Anatolia."),
    (12, 10, "Constantinople was conquered in 1453 by Sultan Mehmed II and became the capital, Istanbul."),
    (12, 21, "The Republic of Turkey was proclaimed on 29 October 1923 with Mustafa Kemal Atatürk as president."),
]

# (notebook_id, user_id, role, content, citations_json, created_at)
MESSAGES = [
    (1, 1, "user", "What do mitochondria do?", None, at(20, 15)),
    (1, 1, "assistant", "Mitochondria produce most of the cell's energy as ATP through cellular respiration "
     "[cell_biology.pdf, p. 2].", cite((1, "cell_biology.pdf", 2)), at(20, 15, 1)),
    (1, 1, "user", "What is a gene?", None, at(24, 16)),
    (1, 1, "assistant", "A gene is a section of DNA that holds the instructions for making one protein "
     "[genetics_lecture.pdf, p. 5].", cite((2, "genetics_lecture.pdf", 5)), at(24, 16, 1)),
    (2, 1, "user", "What is the difference between a primary key and a foreign key?", None, at(27, 19)),
    (2, 1, "assistant", "A primary key uniquely identifies each row [sql_basics.pdf, p. 1]. A foreign key "
     "links a row to a row in another table [sql_basics.pdf, p. 3].",
     cite((3, "sql_basics.pdf", 1), (3, "sql_basics.pdf", 3)), at(27, 19, 1)),
    (2, 1, "user", "Who invented SQL?", None, at(27, 20)),
    (2, 1, "assistant", "I couldn't find this in your files. Try uploading a file that covers it.",
     None, at(27, 20, 1)),  # the "not in the PDFs" answer has no citations
    (3, 2, "user", "Explain Newton's second law.", None, at(18, 12)),
    (3, 2, "assistant", "Force equals mass times acceleration, F = m a [newton_laws.pdf, p. 3].",
     cite((7, "newton_laws.pdf", 3)), at(18, 12, 1)),
    (5, 3, "user", "What causes a deadlock?", None, at(26, 22)),
    (5, 3, "assistant", "A deadlock needs four conditions at once: mutual exclusion, hold and wait, "
     "no preemption and circular wait [processes_and_threads.pdf, p. 15].",
     cite((8, "processes_and_threads.pdf", 15)), at(26, 22, 1)),
    (7, 4, "user", "When was Istanbul conquered?", None, at(23, 17)),
    (7, 4, "assistant", "Constantinople was conquered in 1453 by Sultan Mehmed II [ottoman_empire.pdf, p. 10].",
     cite((12, "ottoman_empire.pdf", 10)), at(23, 17, 1)),
]

# (notebook_id, user_id, scope, source_ids_json, length, content, citations_json, created_at)
SUMMARIES = [
    (1, 1, "source", "[1]", "short", "Cells are the unit of life; mitochondria make ATP and ribosomes build "
     "proteins.", cite((1, "cell_biology.pdf", 1), (1, "cell_biology.pdf", 2)), at(21, 10)),
    (1, 1, "notebook", "[1, 2]", "detailed", "All living things are made of cells. The membrane controls what "
     "enters the cell, mitochondria make energy and ribosomes build proteins. DNA is a double helix, and a "
     "gene is a section of DNA that codes for one protein.",
     cite((1, "cell_biology.pdf", 4), (2, "genetics_lecture.pdf", 1), (2, "genetics_lecture.pdf", 5)), at(24, 17)),
    (2, 1, "source", "[4]", "short", "1NF needs atomic values, 2NF removes partial dependencies and 3NF "
     "removes transitive dependencies.", cite((4, "normalization.pdf", 2), (4, "normalization.pdf", 9)),
     at(26, 9)),
    (5, 3, "notebook", "[8, 9]", "short", "Processes have their own memory while threads share it. Paging "
     "lets memory be split into fixed-size pages.",
     cite((8, "processes_and_threads.pdf", 4), (9, "memory_management.pdf", 3)), at(25, 21)),
]


def question(text: str, options: list[str], answer: int, source_id: int, page: int) -> dict:
    """One multiple-choice question as stored in quizzes.questions_json."""
    return {"question": text, "options": options, "answer": answer, "source_id": source_id, "page": page}


# (id, notebook_id, user_id, title, questions, created_at)
QUIZZES = [
    (1, 2, 1, "SQL basics quiz", [
        question("What does a primary key do?",
                 ["Links two tables", "Uniquely identifies a row", "Sorts the table", "Deletes rows"], 1, 3, 1),
        question("Which command adds new rows?", ["SELECT", "UPDATE", "INSERT", "DELETE"], 2, 3, 6),
        question("What does 3NF remove?", ["Partial dependencies", "Transitive dependencies",
                                           "Primary keys", "NULL values"], 1, 4, 9),
    ], at(27, 21)),
    (2, 1, 1, "Cells and genetics", [
        question("Which part of the cell makes ATP?", ["Ribosome", "Nucleus", "Mitochondria", "Membrane"], 2, 1, 2),
        question("Which base is NOT in DNA?", ["Adenine", "Uracil", "Guanine", "Cytosine"], 1, 2, 1),
    ], at(24, 18)),
    (3, 3, 2, "Newton's laws", [
        question("What is F = m a?", ["First law", "Second law", "Third law", "Law of gravity"], 1, 7, 3),
        question("Every action has an equal and opposite...", ["force", "mass", "reaction", "speed"], 2, 7, 5),
    ], at(18, 13)),
    (4, 5, 3, "OS midterm practice", [
        question("What do threads in one process share?", ["Stack", "Registers", "Memory", "Nothing"], 2, 8, 4),
        question("What is a page fault?", ["A broken RAM chip", "Using a page not in RAM",
                                           "A full disk", "A deadlock"], 1, 9, 8),
        question("How many conditions does a deadlock need?", ["2", "3", "4", "5"], 2, 8, 15),
    ], at(26, 23)),
]

# (quiz_id, user_id, answers, created_at). Score and total are worked out from the quiz.
QUIZ_ATTEMPTS = [
    (1, 1, [1, 2, 0], at(27, 21, 10)),
    (1, 1, [1, 2, 1], at(28, 9)),  # second try, full marks
    (2, 1, [2, 0], at(24, 18, 15)),
    (3, 2, [1, 2], at(18, 13, 10)),
    (4, 3, [0, 1, 3], at(26, 23, 20)),
]


def build(path: Path) -> None:
    """Delete the old file and write a fresh sample database at path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    notebook_of = {s[0]: s[1] for s in SOURCES}
    owner_of = {s[0]: s[2] for s in SOURCES}
    conn = sqlite3.connect(path)
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.executemany(
            "INSERT INTO users (id, first_name, email, password_hash, created_at) VALUES (?, ?, ?, ?, ?)",
            [(uid, name, email, DEMO_HASH, created) for uid, name, email, created in USERS],
        )
        conn.executemany(
            "INSERT INTO notebooks (id, user_id, name, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            NOTEBOOKS,
        )
        conn.executemany(
            "INSERT INTO sources (id, notebook_id, user_id, file_name, stored_path, page_count,"
            " status, error_message, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [(sid, nb, uid, name, f"data/uploads/{uid}/{name}", pages, status, err, created)
             for sid, nb, uid, name, pages, status, err, created in SOURCES],
        )
        chunk_rows = []
        next_index: dict[int, int] = {}
        for sid, page, text in CHUNK_TEXTS:
            index = next_index.get(sid, 0)
            next_index[sid] = index + 1
            chunk_rows.append((sid, notebook_of[sid], page, index, text))
        conn.executemany(
            "INSERT INTO chunks (source_id, notebook_id, page_number, chunk_index, text)"
            " VALUES (?, ?, ?, ?, ?)",
            chunk_rows,
        )
        conn.executemany(
            "INSERT INTO messages (notebook_id, user_id, role, content, citations_json, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            MESSAGES,
        )
        conn.executemany(
            "INSERT INTO summaries (notebook_id, user_id, scope, source_ids_json, length, content,"
            " citations_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            SUMMARIES,
        )
        conn.executemany(
            "INSERT INTO quizzes (id, notebook_id, user_id, title, questions_json, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            [(qid, nb, uid, title, json.dumps(qs, ensure_ascii=False), created)
             for qid, nb, uid, title, qs, created in QUIZZES],
        )
        answer_keys = {qid: [q["answer"] for q in qs] for qid, _, _, _, qs, _ in QUIZZES}
        conn.executemany(
            "INSERT INTO quiz_attempts (quiz_id, user_id, answers_json, score, total, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            [(qid, uid, json.dumps(answers),
              sum(a == k for a, k in zip(answers, answer_keys[qid])), len(answer_keys[qid]), created)
             for qid, uid, answers, created in QUIZ_ATTEMPTS],
        )
        conn.commit()
    finally:
        conn.close()
    # Sanity check: every source belongs to the same user as its notebook.
    owners = {nb[0]: nb[1] for nb in NOTEBOOKS}
    assert all(owners[notebook_of[s]] == owner_of[s] for s in notebook_of), "source owner mismatch"


if __name__ == "__main__":
    target = config.sample_db_path()
    build(target)
    print(f"Wrote {target}")
