"""The conveyor belt: save an uploaded PDF, read it, cut it up, embed it and mark it ready."""

import re
import secrets
import shutil
from pathlib import Path
from typing import Callable

from edumind import config
from edumind.db import chunks as chunks_db
from edumind.db import notebooks, sources
from edumind.errors import EduMindError, NoTextError, log_error, log_info
from edumind.rag import vector_store
from edumind.rag.chunker import chunk_pages
from edumind.rag.embedder import embed_texts
from edumind.rag.pdf_reader import extract_pages


def _notebook_folder(user_id: int, notebook_id: int) -> Path:
    """The folder holding the uploaded files of one notebook."""
    return config.upload_dir() / f"user_{user_id}" / f"notebook_{notebook_id}"


def _clean_up(notebook_id: int, source_id: int) -> None:
    """Remove any chunks and vectors already added for a source."""
    vector_store.remove_ids(notebook_id, chunks_db.get_chunk_ids_for_source(source_id))
    chunks_db.delete_chunks_for_source(source_id)


def _process(
    notebook_id: int, source_id: int, path: Path, report: Callable[[float, str], None]
) -> int:
    """Read, split and embed one saved file. Returns its number of pages."""
    report(0.1, "Reading PDF…")
    pages = extract_pages(path)
    report(0.3, "Splitting into passages…")
    chunks = chunk_pages(pages, source_id)
    chunk_ids = chunks_db.add_chunks(notebook_id, chunks)
    report(0.5, "Understanding the text…")
    vector_store.add_vectors(notebook_id, chunk_ids, embed_texts([c.text for c in chunks]))
    return len(pages)


def index_source(
    user_id: int,
    notebook_id: int,
    file_name: str,
    file_bytes: bytes,
    progress: Callable[[float, str], None] | None = None,
) -> dict:
    """Turn an uploaded PDF into searchable passages. Returns the source row, even when it failed."""
    notebooks.get_notebook(user_id, notebook_id)
    if not file_bytes:
        raise EduMindError("This file is empty.", "indexer")
    if len(file_bytes) > config.MAX_FILE_MB * 1024 * 1024:
        raise EduMindError(
            f"This file is larger than {config.MAX_FILE_MB} MB. Please upload a smaller PDF.", "indexer"
        )

    report = progress or (lambda value, message: None)
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", file_name)
    path = _notebook_folder(user_id, notebook_id) / f"{secrets.token_hex(4)}_{safe_name}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(file_bytes)
    source_id = sources.add_source(user_id, notebook_id, file_name, str(path))

    try:
        page_count = _process(notebook_id, source_id, path, report)
        sources.set_source_ready(source_id, page_count)
        report(1.0, "Ready")
    except NoTextError as error:
        sources.set_source_status(source_id, "no_text", error.user_message)
        _clean_up(notebook_id, source_id)
    except EduMindError as error:
        sources.set_source_status(source_id, "failed", error.user_message)
        _clean_up(notebook_id, source_id)
    except Exception as exc:  # anything unexpected must still leave a clear "Failed" status
        log_error("indexer", "Indexing failed", exc)
        sources.set_source_status(source_id, "failed", "Something went wrong while processing this file.")
        _clean_up(notebook_id, source_id)
    return sources.get_source(user_id, source_id)


def remove_source(user_id: int, source_id: int) -> None:
    """Delete a student's source with its vectors, chunks and stored file."""
    source = sources.get_source(user_id, source_id)
    _clean_up(source["notebook_id"], source_id)
    Path(source["stored_path"]).unlink(missing_ok=True)
    sources.delete_source_row(user_id, source_id)
    log_info("indexer", f"removed source {source_id}")


def delete_notebook_data(user_id: int, notebook_id: int) -> None:
    """Delete a student's notebook with its search index and uploaded files."""
    notebooks.get_notebook(user_id, notebook_id)
    vector_store.delete_index(notebook_id)
    shutil.rmtree(_notebook_folder(user_id, notebook_id), ignore_errors=True)
    notebooks.delete_notebook(user_id, notebook_id)
