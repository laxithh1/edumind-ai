"""Step three of the AI pipeline: turn text into embeddings (vectors that capture meaning)."""

from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from edumind import config
from edumind.errors import EduMindError, log_info


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    """Load the embedding model once and reuse it on every call."""
    try:
        return SentenceTransformer(config.EMBEDDING_MODEL)
    except Exception as exc:  # download or file problems come in many error types
        raise EduMindError(
            "Could not load the embedding model. The first run needs internet to download it (about 500 MB).",
            "embedder",
        ) from exc


def embed_texts(texts: list[str]) -> np.ndarray:
    """Embed many texts. Returns float32 rows of length 1, shape (len(texts), EMBEDDING_DIM)."""
    if not texts:
        return np.empty((0, config.EMBEDDING_DIM), dtype=np.float32)
    vectors = get_model().encode(
        texts, batch_size=32, normalize_embeddings=True, show_progress_bar=False, convert_to_numpy=True
    )
    return vectors.astype(np.float32)


def embed_query(text: str) -> np.ndarray:
    """Embed one question. Returns a vector of shape (EMBEDDING_DIM,)."""
    if not text.strip():
        raise EduMindError("Text to embed is empty.", "embedder")
    return embed_texts([text])[0]


if __name__ == "__main__":
    # Try it:  python -m edumind.rag.embedder
    question = embed_query("What uniquely identifies each row in a table?")
    sentences = [
        "A primary key uniquely identifies each row in a table.",
        "TCP provides reliable, ordered delivery of data between applications.",
    ]
    for sentence, vector in zip(sentences, embed_texts(sentences)):
        log_info("embedder", f"{float(question @ vector):.3f}  {sentence}")
