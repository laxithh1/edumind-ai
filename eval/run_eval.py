"""T-38: ask EduMind every evaluation question and record the results in a CSV.

Run: python -m eval.run_eval --model deepseek-flash --out eval/results/flash.csv [--limit N]
"""

import os

if __name__ == "__main__":
    # Set before importing edumind, so evaluation never touches the real data folder.
    os.environ["EDUMIND_DATA_DIR"] = "eval/.data"
    # Use the separate evaluation key when there is one, so its cost is tracked apart from the app.
    from dotenv import load_dotenv

    load_dotenv()
    if os.getenv("DEEPSEEK_EVAL_API_KEY"):
        os.environ["DEEPSEEK_API_KEY"] = os.environ["DEEPSEEK_EVAL_API_KEY"]

import argparse
import csv
import json
import time
from pathlib import Path
from typing import Callable

from edumind import config
from edumind.auth.service import log_in, sign_up
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook, list_notebooks
from edumind.db.sources import list_sources
from edumind.errors import EduMindError, log_error, log_info
from edumind.models import LLMResponse
from edumind.rag.answerer import answer_question
from edumind.rag.indexer import index_source
from edumind.rag.llm import ask_llm

EVAL_DIR = Path(__file__).parent
QUESTIONS_FILE = EVAL_DIR / "questions.json"
PDF_DIR = EVAL_DIR / "pdfs"
EVAL_EMAIL = "eval@edumind.local"
EVAL_PASSWORD = "evaluation-only"
EVAL_NOTEBOOK = "Evaluation"

COLUMNS = [
    "id", "type", "answerable", "question", "expected_answer", "expected_file", "expected_pages",
    "found", "answer", "cited", "citation_ok", "honest", "latency_s", "input_tokens",
    "output_tokens", "cost_usd", "correct",
]


def score_row(
    cited: list[tuple[str, int]],
    expected_file: str,
    expected_pages: list[int],
    answerable: bool,
    found: bool,
) -> dict:
    """Score citations (answerable and found rows) and honesty (unanswerable rows). Blank = not scored."""
    citation_ok: bool | str = ""
    honest: bool | str = ""
    if answerable and found:
        citation_ok = any(file == expected_file and page in expected_pages for file, page in cited)
    if not answerable:
        honest = not found
    return {"citation_ok": citation_ok, "honest": honest}


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float | str:
    """Price of one call in USD from config.MODEL_PRICES_PER_MTOK, or blank if the price is unknown."""
    prices = config.MODEL_PRICES_PER_MTOK.get(model)
    if not prices or prices["input"] is None or prices["output"] is None:
        return ""
    return (input_tokens * prices["input"] + output_tokens * prices["output"]) / 1_000_000


def run_questions(
    questions: list[dict],
    user_id: int,
    notebook_id: int,
    model: str,
    llm: Callable[..., LLMResponse] = ask_llm,
) -> list[dict]:
    """Ask every question, time it, and return one result row per question."""
    rows = []
    for number, item in enumerate(questions, start=1):
        log_info("eval", f"{number}/{len(questions)} {item['id']}")
        start = time.perf_counter()
        try:
            answer = answer_question(user_id, notebook_id, item["question"], llm=llm, model=model)
            text, found = answer.text, answer.found
            cited = [(c.file_name, c.page_number) for c in answer.citations]
            input_tokens, output_tokens = answer.input_tokens, answer.output_tokens
        except EduMindError as error:
            text, found, cited, input_tokens, output_tokens = f"ERROR: {error.user_message}", False, [], 0, 0
        latency = time.perf_counter() - start

        row = {
            "id": item["id"],
            "type": item["type"],
            "answerable": item["answerable"],
            "question": item["question"],
            "expected_answer": item["expected_answer"],
            "expected_file": item["file"],
            "expected_pages": " ".join(str(page) for page in item["pages"]),
            "found": found,
            "answer": text,
            "cited": "; ".join(f"{file} p{page}" for file, page in cited),
            "latency_s": round(latency, 2),
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost_usd": cost_usd(model, input_tokens, output_tokens),
            "correct": "",
        }
        row.update(score_row(cited, item["file"], item["pages"], item["answerable"], found))
        rows.append({column: row[column] for column in COLUMNS})
    return rows


def _eval_user_id() -> int:
    """Log in as the evaluation account, signing it up the first time."""
    try:
        return log_in(EVAL_EMAIL, EVAL_PASSWORD)["id"]
    except EduMindError:
        return sign_up("Evaluation", EVAL_EMAIL, EVAL_PASSWORD)["id"]


def _eval_notebook_id(user_id: int) -> int:
    """The 'Evaluation' notebook, created the first time."""
    for notebook in list_notebooks(user_id):
        if notebook["name"] == EVAL_NOTEBOOK:
            return notebook["id"]
    return create_notebook(user_id, EVAL_NOTEBOOK)


def _index_pdfs(user_id: int, notebook_id: int) -> None:
    """Index every PDF in eval/pdfs/ that isn't already a ready source."""
    ready = {s["file_name"] for s in list_sources(user_id, notebook_id) if s["status"] == "ready"}
    for pdf in sorted(PDF_DIR.glob("*.pdf")):
        if pdf.name in ready:
            continue
        log_info("eval", f"indexing {pdf.name} (the first run takes a few minutes)")
        index_source(user_id, notebook_id, pdf.name, pdf.read_bytes())


def _write_csv(rows: list[dict], out: Path) -> None:
    """Write the rows as UTF-8 with BOM, so Excel shows Turkish letters correctly."""
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def _rate(values: list) -> str:
    """Share of True among the scored (non-blank) values, as a % string."""
    scored = [value for value in values if value != ""]
    if not scored:
        return "n/a"
    return f"{100 * sum(1 for value in scored if value is True) / len(scored):.1f}%"


def _print_summary(rows: list[dict]) -> None:
    """Print the headline numbers for this run."""
    costs = [row["cost_usd"] for row in rows if row["cost_usd"] != ""]
    average_latency = sum(row["latency_s"] for row in rows) / len(rows) if rows else 0
    log_info("eval", f"questions run: {len(rows)}")
    log_info("eval", f"citation_ok rate: {_rate([row['citation_ok'] for row in rows])}")
    log_info("eval", f"honest rate: {_rate([row['honest'] for row in rows])}")
    log_info("eval", f"average latency: {average_latency:.2f} s")
    log_info("eval", f"total cost: ${sum(costs):.4f}" if costs else "total cost: n/a (no prices)")


def main() -> None:
    """Parse the command line, set up the evaluation account, run the questions and save the CSV."""
    parser = argparse.ArgumentParser(description="Run the EduMind evaluation questions.")
    parser.add_argument("--model", required=True, help="model id, e.g. deepseek-flash")
    parser.add_argument("--out", required=True, help="CSV file to write")
    parser.add_argument("--limit", type=int, default=None, help="only run the first N questions")
    args = parser.parse_args()

    try:
        questions = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))
        if args.limit:
            questions = questions[: args.limit]
        config.ensure_dirs()
        init_db()
        user_id = _eval_user_id()
        notebook_id = _eval_notebook_id(user_id)
        _index_pdfs(user_id, notebook_id)
        rows = run_questions(questions, user_id, notebook_id, args.model)
        _write_csv(rows, Path(args.out))
        log_info("eval", f"saved {args.out}")
        _print_summary(rows)
    except EduMindError:
        raise SystemExit(1)  # the error line was already printed
    except Exception as exc:  # noqa: BLE001 - the edge of the script
        log_error("eval", "The evaluation stopped unexpectedly.", exc)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
