"""The search index: one FAISS file per notebook. Internal: callers check ownership first (AGENTS.md rule 6)."""

from pathlib import Path

import faiss
import numpy as np

from edumind import config
from edumind.errors import EduMindError


def _index_path(notebook_id: int) -> Path:
    """Where the index file of one notebook lives."""
    return config.index_dir() / f"notebook_{notebook_id}.faiss"


def _load(notebook_id: int) -> faiss.Index | None:
    """Read a notebook's index from disk. None if it has no index yet."""
    path = _index_path(notebook_id)
    if not path.exists():
        return None
    try:
        return faiss.read_index(str(path))
    except RuntimeError as exc:  # FAISS reports a damaged file as a RuntimeError
        raise EduMindError(
            "The search index for this notebook is damaged. Please re-upload its sources.", "vector_store"
        ) from exc


def _save(notebook_id: int, index: faiss.Index) -> None:
    """Write a notebook's index to disk."""
    path = _index_path(notebook_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(path))


def add_vectors(notebook_id: int, ids: list[int], vectors: np.ndarray) -> None:
    """Store vectors under the given chunk ids."""
    if vectors.ndim != 2 or len(ids) != vectors.shape[0] or vectors.shape[1] != config.EMBEDDING_DIM:
        raise EduMindError("Vector data doesn't match the expected size.", "vector_store")
    index = _load(notebook_id)
    if index is None:
        index = faiss.IndexIDMap2(faiss.IndexFlatIP(config.EMBEDDING_DIM))
    index.add_with_ids(vectors.astype(np.float32), np.array(ids, dtype=np.int64))
    _save(notebook_id, index)


def search(notebook_id: int, query_vector: np.ndarray, k: int) -> list[tuple[int, float]]:
    """Find the k closest chunks. Returns (chunk id, score) pairs, best first."""
    index = _load(notebook_id)
    if index is None or index.ntotal == 0:
        return []
    query = query_vector.astype(np.float32).reshape(1, -1)
    scores, ids = index.search(query, min(k, index.ntotal))
    return [(int(chunk_id), float(score)) for chunk_id, score in zip(ids[0], scores[0]) if chunk_id != -1]


def remove_ids(notebook_id: int, ids: list[int]) -> int:
    """Remove vectors by chunk id and return how many were removed."""
    index = _load(notebook_id)
    if index is None or not ids:
        return 0
    removed = int(index.remove_ids(np.array(ids, dtype=np.int64)))
    _save(notebook_id, index)
    return removed


def count(notebook_id: int) -> int:
    """How many vectors a notebook's index holds."""
    index = _load(notebook_id)
    return 0 if index is None else int(index.ntotal)


def delete_index(notebook_id: int) -> None:
    """Delete a notebook's index file. No error if it doesn't exist."""
    _index_path(notebook_id).unlink(missing_ok=True)
