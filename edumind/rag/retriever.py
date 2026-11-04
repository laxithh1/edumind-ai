"""The "R" in RAG: find the passages most related to a question."""

from edumind import config
from edumind.db.chunks import get_chunks_by_ids
from edumind.db.notebooks import get_notebook
from edumind.db.sources import get_source
from edumind.errors import EduMindError, log_info
from edumind.models import RetrievedChunk
from edumind.rag import vector_store
from edumind.rag.embedder import embed_query


def retrieve(
    user_id: int,
    notebook_id: int,
    question: str,
    k: int | None = None,
    source_ids: list[int] | None = None,
) -> list[RetrievedChunk]:
    """Return the k closest passages of the student's notebook, best first."""
    if not question.strip():
        raise EduMindError("Please type a question.", "retriever")
    get_notebook(user_id, notebook_id)
    for source_id in source_ids or []:
        if get_source(user_id, source_id)["notebook_id"] != notebook_id:
            raise EduMindError("Source not found.", "retriever")

    k = config.TOP_K if k is None else k
    # With a source filter, search wider so enough passages survive the filter.
    hits = vector_store.search(notebook_id, embed_query(question), k * 5 if source_ids else k)
    chunks = get_chunks_by_ids([chunk_id for chunk_id, _ in hits])

    results = []
    for chunk_id, score in hits:
        chunk = chunks.get(chunk_id)
        if chunk is None or (source_ids and chunk["source_id"] not in source_ids):
            continue
        results.append(
            RetrievedChunk(
                chunk_id=chunk_id,
                source_id=chunk["source_id"],
                file_name=chunk["file_name"],
                page_number=chunk["page_number"],
                text=chunk["text"],
                score=score,
            )
        )
    results = sorted(results, key=lambda result: result.score, reverse=True)[:k]
    top_score = f"{results[0].score:.3f}" if results else "none"
    log_info("retriever", f"{len(results)} results, top score {top_score}")
    return results
