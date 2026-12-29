"""Tests for eval/summarize_results.py (T-40), using tiny made-up graded CSVs."""

import csv
from pathlib import Path

from eval.summarize_results import compute_metrics, main

COLUMNS = [
    "id", "type", "answerable", "question", "expected_answer", "expected_file", "expected_pages",
    "found", "answer", "cited", "citation_ok", "honest", "latency_s", "input_tokens",
    "output_tokens", "cost_usd", "correct",
]


def make_row(answerable: bool, found: bool, citation_ok: str = "", honest: str = "",
             correct: str = "") -> dict:
    """One graded row with only the fields these tests care about filled in."""
    return {
        "answerable": str(answerable), "found": str(found), "citation_ok": citation_ok,
        "honest": honest, "correct": correct, "latency_s": "2.0", "cost_usd": "0.001",
    }


def write_csv(path: Path, rows: list[dict]) -> Path:
    """Write rows as a graded CSV with every column the runner produces."""
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        for number, row in enumerate(rows, start=1):
            writer.writerow({column: "" for column in COLUMNS} | {"id": f"Q{number:02d}"} | row)
    return path


def test_strict_accuracy_counts_only_y() -> None:
    rows = [make_row(True, True, "True", correct=grade) for grade in ["y", "y", "y", "n"]]
    assert compute_metrics(rows)["strict_accuracy"] == 75.0


def test_honesty_is_share_of_unanswerable_rows_that_were_honest() -> None:
    rows = [make_row(False, False, honest="True"), make_row(False, True, honest="False")]
    assert compute_metrics(rows)["honesty"] == 50.0


def test_citation_correctness_only_counts_answerable_rows_that_were_found() -> None:
    rows = [
        make_row(True, True, citation_ok="True", correct="y"),
        make_row(True, True, citation_ok="False", correct="n"),
        make_row(True, False, correct="n"),  # not found: must not count
        make_row(False, True, honest="False"),  # unanswerable: must not count
    ]
    assert compute_metrics(rows)["citation_correctness"] == 50.0


def test_command_creates_chart_and_summary(tmp_path: Path) -> None:
    rows = [
        make_row(True, True, "True", correct="y"),
        make_row(True, True, "False", correct="partial"),
        make_row(False, False, honest="True"),
    ]
    first = write_csv(tmp_path / "modelA_graded.csv", rows)
    second = write_csv(tmp_path / "modelB_graded.csv", rows)

    assert main([str(first), str(second)]) == 0
    assert (tmp_path / "chart.png").is_file()
    assert (tmp_path / "summary.md").is_file()
