"""T-37: check eval/questions.json. Run with: python eval/check_questions.py"""

import json
import sys
from pathlib import Path

import fitz  # PyMuPDF

# Let "python eval/check_questions.py" find the edumind package in the project folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from edumind.errors import log_error  # noqa: E402

WHERE = "check_questions"
EVAL_DIR = Path(__file__).resolve().parent
QUESTIONS_FILE = EVAL_DIR / "questions.json"
PDF_DIR = EVAL_DIR / "pdfs"
EXPECTED_TOTAL = 50
EXPECTED_ANSWERABLE = 40
EXPECTED_UNANSWERABLE = 10


def load_questions() -> list[dict] | None:
    """Read questions.json, or log the problem and return None."""
    if not QUESTIONS_FILE.exists():
        log_error(WHERE, f"{QUESTIONS_FILE.name} was not found in {EVAL_DIR}.")
        return None
    try:
        items = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        log_error(WHERE, f"{QUESTIONS_FILE.name} is not valid JSON: {exc}")
        return None
    if not isinstance(items, list):
        log_error(WHERE, f"{QUESTIONS_FILE.name} must contain a list of questions.")
        return None
    return items


def pdf_page_count(file_name: str, cache: dict[str, int | None]) -> int | None:
    """Page count of a PDF in eval/pdfs/, or None if it is missing or can't be opened."""
    if file_name not in cache:
        path = PDF_DIR / file_name
        if not path.is_file():
            cache[file_name] = None
        else:
            try:
                with fitz.open(path) as doc:
                    cache[file_name] = doc.page_count
            except Exception:  # a broken PDF is reported as a problem, not a crash
                cache[file_name] = None
    return cache[file_name]


def check_counts(items: list[dict]) -> list[str]:
    """Check the total, unique ids, and the answerable/unanswerable split."""
    problems = []
    if len(items) != EXPECTED_TOTAL:
        problems.append(f"expected {EXPECTED_TOTAL} items, found {len(items)}.")

    seen: set[str] = set()
    for item in items:
        item_id = item.get("id")
        if item_id in seen:
            problems.append(f"id {item_id} is used more than once.")
        seen.add(item_id)

    answerable = sum(1 for item in items if item.get("answerable") is True)
    unanswerable = sum(1 for item in items if item.get("answerable") is False)
    if answerable != EXPECTED_ANSWERABLE:
        problems.append(f"expected {EXPECTED_ANSWERABLE} answerable items, found {answerable}.")
    if unanswerable != EXPECTED_UNANSWERABLE:
        problems.append(f"expected {EXPECTED_UNANSWERABLE} unanswerable items, found {unanswerable}.")
    return problems


def check_sources(items: list[dict]) -> list[str]:
    """Check that every answerable item points to a real PDF and real pages."""
    problems = []
    cache: dict[str, int | None] = {}
    for item in items:
        if item.get("answerable") is not True:
            continue
        item_id = item.get("id", "?")
        file_name = item.get("file", "")
        page_count = pdf_page_count(file_name, cache) if file_name else None
        if page_count is None:
            problems.append(f"{item_id}: file '{file_name}' was not found in eval/pdfs/ or can't be opened.")
            continue
        pages = item.get("pages")
        if not isinstance(pages, list) or not pages:
            problems.append(f"{item_id}: answerable items need at least one page.")
            continue
        for page in pages:
            if not isinstance(page, int) or not 1 <= page <= page_count:
                problems.append(f"{item_id}: page {page} is outside '{file_name}' (1-{page_count}).")
    return problems


def main() -> int:
    """Run every check. Prints each problem, or 'OK: 50 questions'. Returns the exit code."""
    items = load_questions()
    if items is None:
        return 1
    problems = check_counts(items) + check_sources(items)
    for problem in problems:
        log_error(WHERE, problem)
    if problems:
        return 1
    print(f"OK: {len(items)} questions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
