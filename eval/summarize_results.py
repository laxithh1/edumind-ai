"""T-40: turn the graded evaluation CSVs into a table and one chart for the report.

Run: python -m eval.summarize_results eval/results/flash_graded.csv eval/results/pro_graded.csv
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to a file, no window
import matplotlib.pyplot as plt  # noqa: E402

from edumind.errors import EduMindError, log_info  # noqa: E402

RESULTS_DIR = Path("eval/results")
REQUIRED_COLUMNS = ["answerable", "found", "citation_ok", "honest", "correct", "latency_s", "cost_usd"]
TARGETS = {"Answer accuracy (strict) %": 80, "Citation correctness %": 90, "Honesty %": 90}
COLORS = ["#3A4CC9", "#12856F"]  # first model, second model
CHART_MEASURES = ["Answer accuracy (strict) %", "Citation correctness %", "Honesty %"]


def _percent(part: int, whole: int) -> float | None:
    """part / whole as a % rounded to 1 decimal, or None when there is nothing to count."""
    return round(100 * part / whole, 1) if whole else None


def load_rows(path: Path) -> list[dict]:
    """Read one graded CSV, raising a friendly error if the file or a column is missing."""
    if not path.exists():
        raise EduMindError(f"File not found: {path}", "summarize_results")
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    missing = [column for column in REQUIRED_COLUMNS if rows and column not in rows[0]]
    if not rows or missing:
        raise EduMindError(f"{path.name} is missing columns: {', '.join(missing) or 'all rows'}", "summarize_results")
    return rows


def compute_metrics(rows: list[dict]) -> dict:
    """The report's measures for one model's graded rows."""
    answerable = [row for row in rows if row["answerable"] == "True"]
    unanswerable = [row for row in rows if row["answerable"] != "True"]
    found = [row for row in answerable if row["found"] == "True"]
    grades = [row["correct"].strip().lower() for row in answerable]
    costs = [float(row["cost_usd"]) for row in rows if row["cost_usd"]]
    return {
        "Answer accuracy (strict) %": _percent(grades.count("y"), len(answerable)),
        "Answer accuracy (lenient) %": _percent(grades.count("y") + grades.count("partial"), len(answerable)),
        "Citation correctness %": _percent(sum(row["citation_ok"] == "True" for row in found), len(found)),
        "Honesty %": _percent(sum(row["honest"] == "True" for row in unanswerable), len(unanswerable)),
        "Wrong 'not found' %": _percent(len(answerable) - len(found), len(answerable)),
        "Average latency (s)": round(sum(float(row["latency_s"]) for row in rows) / len(rows), 2),
        "Average cost per question (USD)": round(sum(costs) / len(rows), 5) if costs else None,
        "Total cost (USD)": round(sum(costs), 4) if costs else None,
    }


def _show(value: float | None) -> str:
    """A table cell: the number, or n/a."""
    return "n/a" if value is None else f"{value:g}"


def write_tables(results: dict[str, dict], out_dir: Path) -> None:
    """Write summary.md (models as columns, plus targets) and summary.csv."""
    models = list(results)
    measures = list(next(iter(results.values())))
    lines = ["| Measure | " + " | ".join(models) + " |", "| --- |" + " --- |" * len(models)]
    for measure in measures:
        lines.append(f"| {measure} | " + " | ".join(_show(results[m][measure]) for m in models) + " |")
    lines.append("")
    lines.append("Targets: accuracy 80%, citation 90%, honesty 90%.")
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    with open(out_dir / "summary.csv", "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["measure", *models])
        for measure in measures:
            writer.writerow([measure, *(results[m][measure] for m in models)])


def draw_chart(results: dict[str, dict], out_dir: Path) -> None:
    """Grouped bars for accuracy, citations and honesty, with dashed target lines."""
    figure, axes = plt.subplots(figsize=(8, 4.5))
    width = 0.8 / len(results)
    for index, (model, metrics) in enumerate(results.items()):
        positions = [x + index * width - 0.4 + width / 2 for x in range(len(CHART_MEASURES))]
        values = [metrics[measure] or 0 for measure in CHART_MEASURES]
        bars = axes.bar(positions, values, width, label=model, color=COLORS[index % len(COLORS)])
        axes.bar_label(bars, labels=[_show(metrics[m]) for m in CHART_MEASURES], padding=2, fontsize=8)
    for x, measure in enumerate(CHART_MEASURES):
        axes.hlines(TARGETS[measure], x - 0.45, x + 0.45, colors="grey", linestyles="dashed", linewidth=1)
    axes.set_xticks(range(len(CHART_MEASURES)), [m.replace(" %", "") for m in CHART_MEASURES])
    axes.set_ylim(0, 100)
    axes.set_ylabel("%")
    axes.set_title("EduMind evaluation (dashed lines = targets)")
    axes.legend(loc="upper left")
    figure.tight_layout()
    figure.savefig(out_dir / "chart.png", dpi=200)
    plt.close(figure)


def summarize(paths: list[Path], out_dir: Path = RESULTS_DIR) -> dict[str, dict]:
    """Compute every model's measures and write summary.md, summary.csv and chart.png."""
    results = {path.stem.split("_graded")[0]: compute_metrics(load_rows(path)) for path in paths}
    out_dir.mkdir(parents=True, exist_ok=True)
    write_tables(results, out_dir)
    draw_chart(results, out_dir)
    return results


def main() -> None:
    """Command-line entry point."""
    if len(sys.argv) < 2:
        log_info("summarize_results", "usage: python -m eval.summarize_results A_graded.csv B_graded.csv")
        raise SystemExit(1)
    try:
        summarize([Path(arg) for arg in sys.argv[1:]])
    except EduMindError:
        raise SystemExit(1)  # the error line was already printed
    log_info("summarize_results", f"wrote {RESULTS_DIR / 'summary.md'}, summary.csv and chart.png")


if __name__ == "__main__":
    main()
