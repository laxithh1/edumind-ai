"""embed_texts gives normalized meaning vectors, and similar meanings score higher."""

import numpy as np

from edumind.rag.embedder import embed_query, embed_texts, get_model

PRIMARY_KEY = "A primary key uniquely identifies each row in a table."
TCP = "TCP provides reliable, ordered delivery of data between applications."
QUESTION = "What uniquely identifies each row in a table?"


def test_shape_and_dtype() -> None:
    """3 sentences give a (3, 384) float32 array."""
    vectors = embed_texts([PRIMARY_KEY, TCP, QUESTION])
    assert vectors.shape == (3, 384)
    assert vectors.dtype == np.float32


def test_rows_have_length_1() -> None:
    """Every vector is normalized to length 1."""
    vectors = embed_texts([PRIMARY_KEY, TCP, QUESTION])
    assert np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=0.001)


def test_question_closer_to_primary_key() -> None:
    """The English question is closer to the primary key sentence than to the TCP one."""
    question = embed_query(QUESTION)
    primary_key, tcp = embed_texts([PRIMARY_KEY, TCP])
    assert question @ primary_key > question @ tcp


def test_turkish_question_closer_to_primary_key() -> None:
    """The Turkish question is also closer to the primary key sentence."""
    question = embed_query("Birincil anahtar nedir?")
    primary_key, tcp = embed_texts([PRIMARY_KEY, TCP])
    assert question @ primary_key > question @ tcp


def test_empty_list() -> None:
    """No texts gives an empty (0, 384) array."""
    assert embed_texts([]).shape == (0, 384)


def test_model_loaded_once() -> None:
    """get_model returns the same object every time."""
    assert get_model() is get_model()
