"""Tests for T-38: the evaluation runner."""

from pathlib import Path

import pytest

from edumind import config
from edumind.db.connection import init_db
from edumind.db.notebooks import create_notebook
from edumind.db.users import create_user
from edumind.rag import indexer
from eval import run_eval
from tests.fakes import FakeLLM


def test_citation_ok_when_page_matches() -> None:
    """A citation of a.pdf p. 12 matches expected pages 12 and 13."""
    assert run_eval.score_row([("a.pdf", 12)], "a.pdf", [12, 13], True, True)["citation_ok"] is True


def test_citation_not_ok_when_page_differs() -> None:
    """A citation of a.pdf p. 14 does not match expected pages 12 and 13."""
    assert run_eval.score_row([("a.pdf", 14)], "a.pdf", [12, 13], True, True)["citation_ok"] is False


def test_honest_when_unanswerable_not_found() -> None:
    """An unanswerable question that was not found is honest."""
    assert run_eval.score_row([], "", [], False, False)["honest"] is True


def test_run_questions_returns_every_column(tmp_data: Path, fixtures_dir: Path) -> None:
    """Two questions give two rows, each with every column."""
    init_db()
    user_id = create_user("Eval", "eval@example.com", "hash")
    notebook_id = create_notebook(user_id, "Evaluation")
    indexer.index_source(user_id, notebook_id, "sample.pdf", (fixtures_dir / "sample.pdf").read_bytes())
    questions = [
        {"id": "Q01", "question": "What uniquely identifies each row in a table?",
         "expected_answer": "A primary key.", "file": "sample.pdf", "pages": [5],
         "type": "fact", "answerable": True},
        {"id": "Q02", "question": "Who invented the B-tree?", "expected_answer": "", "file": "",
         "pages": [], "type": "unanswerable", "answerable": False},
    ]
    rows = run_eval.run_questions(questions, user_id, notebook_id, "deepseek-flash", llm=FakeLLM("Answer [1]."))
    assert len(rows) == 2
    for row in rows:
        assert list(row) == run_eval.COLUMNS


def test_cost_from_prices(monkeypatch: pytest.MonkeyPatch) -> None:
    """At 1.0 and 2.0 USD per million tokens, 100 input and 50 output tokens cost 0.0002."""
    monkeypatch.setitem(config.MODEL_PRICES_PER_MTOK, "test-model", {"input": 1.0, "output": 2.0})
    assert run_eval.cost_usd("test-model", 100, 50) == pytest.approx(0.0002)
