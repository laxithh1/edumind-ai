"""T-40: turn graded evaluation CSVs into a results table and one chart for the report.

Run: python -m eval.summarize_results eval/results/<model1>_graded.csv eval/results/<model2>_graded.csv
Writes summary.md, summary.csv and chart.png next to the first graded file.
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to a file, no window
import matplotlib.pyplot as plt  # noqa: E402

from edumind.errors import log_error, log_info  # noqa: E402

WHERE = "summarize_results"
REQUIRED_COLUMNS = ["answerable", "found", "citation_ok", "honest", "latency_s", "cost_usd", "correct"]
TARGETS = {"strict_accuracy": 80, "citation_correctness": 90, "honesty": 90}
MODEL_COLORS = ["#3A4CC9", "#12856F"]  # first file, second file
CHART_MEASURES = [
    ("strict_accuracy", "Answer accuracy (strict)"),
    ("citation_correctness", "Citation correctness"),
    ("honesty", "Honesty"),
]
TABLE_ROWS = [
    ("strict_accuracy", "Answer accuracy (strict)", "%"),
    ("lenient_accuracy", "Answer accuracy (lenient)", "%"),
    ("citation_correctness", "Citation correctness", "%"),
    ("honesty", "Honesty", "%"),
    ("wrong_not_found", 'Wrong "not found"', "%"),
    ("avg_latency_s", "Average latency (s)", "s"),
    ("avg_cost_usd", "Average cost per question (USD)", "usd"),
    ("total_cost_usd", "Total cost (USD)", "usd"),
]


def is_true(value: str | None) -> bool:
    """True for 'True'/'true'/'1'/'yes' as written in the CSV."""
    return str(value or "").strip().lower() in {"true", "1", "yes"}


def percent(part: int, whole: int) -> float | None:
    """part / whole as a percentage rounded to 1 decimal, or None when whole is 0."""
    return round(100 * part / whole, 1) if whole else None


def numbers(rows: list[dict], column: str) -> list[float]:
    """The non-blank numeric values of one column."""
    values = []
    for row in rows:
        text = str(row.get(column) or "").strip()
        if text:
            values.append(float(text))
    return values


def compute_metrics(rows: list[dict]) -> dict:
    """Compute every measure for one model's graded rows."""
    answerable = [r for r in rows if is_true(r.get("answerable"))]
    unanswerable = [r for r in rows if not is_true(r.get("answerable"))]
    found = [r for r in answerable if is_true(r.get("found"))]
    grades = [str(r.get("correct") or "").strip().lower() for r in answerable]
    latencies = numbers(rows, "latency_s")
    costs = numbers(rows, "cost_usd")
    return {
        "strict_accuracy": percent(grades.count("y"), len(answerable)),
        "lenient_accuracy": percent(grades.count("y") + grades.count("partial"), len(answerable)),
        "citation_correctness": percent(sum(is_true(r.get("citation_ok")) for r in found), len(found)),
        "honesty": percent(sum(is_true(r.get("honest")) for r in unanswerable), len(unanswerable)),
        "wrong_not_found": percent(len(answerable) - len(found), len(answerable)),
        "avg_latency_s": round(sum(latencies) / len(latencies), 2) if latencies else None,
        "avg_cost_usd": round(sum(costs) / len(costs), 5) if costs else None,
        "total_cost_usd": round(sum(costs), 4) if costs else None,
    }


def load_graded(path: Path) -> list[dict] | None:
    """Read one graded CSV, or log the problem and return None."""
    if not path.is_file():
        log_error(WHERE, f"file not found: {path}")
        return None
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            log_error(WHERE, f"{path.name} is missing the column(s): {', '.join(missing)}")
            return None
        return list(reader)


def model_name(path: Path) -> str:
    """'sonnet_graded.csv' -> 'sonnet'."""
    return path.stem.split("_graded")[0]


def show(value: float | None, unit: str) -> str:
    """Format one value for the Markdown table."""
    if value is None:
        return "n/a"
    if unit == "%":
        return f"{value:.1f}%"
    if unit == "usd":
        return f"${value:.4f}"
    return f"{value:.2f}"


def write_summary(results: dict[str, dict], folder: Path) -> None:
    """Write summary.md (one table, models as columns) and summary.csv."""
    names = list(results)
    lines = ["| Measure | " + " | ".join(names) + " |", "| --- |" + " --- |" * len(names)]
    for key, label, unit in TABLE_ROWS:
        lines.append(f"| {label} | " + " | ".join(show(results[n][key], unit) for n in names) + " |")
    targets = ", ".join(f"{label.split(' (')[0].lower()} {TARGETS[key]}%" for key, label in CHART_MEASURES)
    lines += ["", f"Targets: {targets}."]
    (folder / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    with (folder / "summary.csv").open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["measure"] + names)
        for key, label, _unit in TABLE_ROWS:
            writer.writerow([label] + ["" if results[n][key] is None else results[n][key] for n in names])


def draw_chart(results: dict[str, dict], folder: Path) -> None:
    """Grouped bars for accuracy, citations and honesty, with dashed target lines."""
    names = list(results)
    width = 0.8 / len(names)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for i, name in enumerate(names):
        values = [results[name][key] or 0 for key, _ in CHART_MEASURES]
        xs = [m + (i - (len(names) - 1) / 2) * width for m in range(len(CHART_MEASURES))]
        bars = ax.bar(xs, values, width, label=name, color=MODEL_COLORS[i % len(MODEL_COLORS)])
        ax.bar_label(bars, labels=[show(results[name][k], "%") for k, _ in CHART_MEASURES], padding=2)
    for m, (key, _label) in enumerate(CHART_MEASURES):
        ax.hlines(TARGETS[key], m - 0.45, m + 0.45, colors="grey", linestyles="dashed")
    ax.set_xticks(range(len(CHART_MEASURES)), [label for _, label in CHART_MEASURES])
    ax.set_ylim(0, 100)
    ax.set_ylabel("%")
    ax.set_title("EduMind evaluation results (dashed lines: targets)", pad=18)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=len(names), frameon=False)
    fig.tight_layout()
    fig.savefig(folder / "chart.png", dpi=200)
    plt.close(fig)


def main(argv: list[str]) -> int:
    """Summarize every graded file given. Returns the exit code."""
    if not argv:
        log_error(WHERE, "give at least one graded CSV file.")
        return 1
    results = {}
    for arg in argv:
        path = Path(arg)
        rows = load_graded(path)
        if rows is None:
            return 1
        results[model_name(path)] = compute_metrics(rows)
    folder = Path(argv[0]).parent
    write_summary(results, folder)
    draw_chart(results, folder)
    log_info(WHERE, f"wrote summary.md, summary.csv and chart.png in {folder}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
