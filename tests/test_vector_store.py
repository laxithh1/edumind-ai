"""Tests for T-17: the FAISS vector store."""

from pathlib import Path

import numpy as np
import pytest

from edumind import config
from edumind.errors import EduMindError
from edumind.rag import vector_store


def _vectors(rows: int = 3) -> np.ndarray:
    """Normalized random vectors with a fixed seed."""
    vectors = np.random.default_rng(42).normal(size=(rows, config.EMBEDDING_DIM)).astype(np.float32)
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


def test_add_and_count(tmp_data: Path) -> None:
    """Adding 3 vectors gives a count of 3."""
    vector_store.add_vectors(1, [10, 11, 12], _vectors())
    assert vector_store.count(1) == 3


def test_search_finds_exact_vector_first(tmp_data: Path) -> None:
    """Searching with vector 11 returns id 11 first with a score of about 1.0."""
    vectors = _vectors()
    vector_store.add_vectors(1, [10, 11, 12], vectors)
    chunk_id, score = vector_store.search(1, vectors[1], 3)[0]
    assert chunk_id == 11
    assert score == pytest.approx(1.0, abs=0.001)


def test_remove_ids(tmp_data: Path) -> None:
    """remove_ids([11]) returns 1, the count drops and 11 is never returned."""
    vectors = _vectors()
    vector_store.add_vectors(1, [10, 11, 12], vectors)
    assert vector_store.remove_ids(1, [11]) == 1
    assert vector_store.count(1) == 2
    assert 11 not in [chunk_id for chunk_id, _ in vector_store.search(1, vectors[1], 3)]


def test_notebooks_do_not_mix(tmp_data: Path) -> None:
    """Vectors added to notebook 1 are not found when searching notebook 2."""
    vectors = _vectors()
    vector_store.add_vectors(1, [10, 11, 12], vectors)
    assert vector_store.search(2, vectors[0], 3) == []


def test_results_survive_restart(tmp_data: Path) -> None:
    """The index is on disk: a new call that loads it still finds results."""
    vectors = _vectors()
    vector_store.add_vectors(1, [10, 11, 12], vectors)
    assert (tmp_data / "indexes" / "notebook_1.faiss").exists()
    assert vector_store.search(1, vectors[0], 1)[0][0] == 10


def test_wrong_width_is_refused(tmp_data: Path) -> None:
    """A vector of width 10 raises the exact size message."""
    with pytest.raises(EduMindError, match="Vector data doesn't match the expected size."):
        vector_store.add_vectors(1, [1], np.zeros((1, 10), dtype=np.float32))


def test_delete_index(tmp_data: Path) -> None:
    """After delete_index, search returns [] and count returns 0."""
    vectors = _vectors()
    vector_store.add_vectors(1, [10, 11, 12], vectors)
    vector_store.delete_index(1)
    assert vector_store.search(1, vectors[0], 3) == []
    assert vector_store.count(1) == 0
