"""Tests for T-40: results tables and chart."""

import csv
from pathlib import Path

from eval import summarize_results

COLUMNS = ["id", "answerable", "found", "citation_ok", "honest", "correct", "latency_s", "cost_usd"]


def _graded_csv(path: Path) -> Path:
    """A tiny made-up graded file: 4 answerable rows (y, y, y, n) and 2 unanswerable (one honest)."""
    rows = [
        ["Q1", "True", "True", "True", "", "y", "1.0", "0.001"],
        ["Q2", "True", "True", "False", "", "y", "1.0", "0.001"],
        ["Q3", "True", "True", "True", "", "y", "1.0", "0.001"],
        ["Q4", "True", "False", "", "", "n", "1.0", "0.001"],
        ["Q5", "False", "False", "", "True", "", "1.0", "0.001"],
        ["Q6", "False", "True", "", "False", "", "1.0", "0.001"],
    ]
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        writer.writerows(rows)
    return path


def test_strict_accuracy(tmp_path: Path) -> None:
    """4 answerable rows graded y, y, y, n give strict accuracy 75.0."""
    rows = summarize_results.load_rows(_graded_csv(tmp_path / "m_graded.csv"))
    assert summarize_results.compute_metrics(rows)["Answer accuracy (strict) %"] == 75.0


def test_honesty(tmp_path: Path) -> None:
    """2 unanswerable rows, one honest, give honesty 50.0."""
    rows = summarize_results.load_rows(_graded_csv(tmp_path / "m_graded.csv"))
    assert summarize_results.compute_metrics(rows)["Honesty %"] == 50.0


def test_citation_counts_only_found_answerable(tmp_path: Path) -> None:
    """Citation correctness is 2 ok out of the 3 answerable rows that were found."""
    rows = summarize_results.load_rows(_graded_csv(tmp_path / "m_graded.csv"))
    assert summarize_results.compute_metrics(rows)["Citation correctness %"] == 66.7


def test_command_creates_chart_and_summary(tmp_path: Path) -> None:
    """Summarizing two graded files writes chart.png and summary.md."""
    first = _graded_csv(tmp_path / "flash_graded.csv")
    second = _graded_csv(tmp_path / "pro_graded.csv")
    out_dir = tmp_path / "results"
    summarize_results.summarize([first, second], out_dir)
    assert (out_dir / "chart.png").exists()
    assert (out_dir / "summary.md").exists()
    assert "| Measure | flash | pro |" in (out_dir / "summary.md").read_text(encoding="utf-8")
