"""The Sources panel (left column): upload PDFs, watch them process, list and delete them."""

from typing import Callable

import streamlit as st

from edumind import config
from edumind.db.sources import list_sources
from edumind.errors import EduMindError
from edumind.rag import indexer
from edumind.ui import session


def process_uploads(
    user_id: int,
    notebook_id: int,
    files: list[tuple[str, bytes]],
    make_progress: Callable[[str], Callable[[float, str], None]] | None = None,
) -> list[dict]:
    """Index every (name, bytes) file. Returns one result dict per file."""
    results = []
    for name, data in files:
        progress = make_progress(name) if make_progress else None
        try:
            results.append(indexer.index_source(user_id, notebook_id, name, data, progress))
        except EduMindError as error:
            results.append(
                {"file_name": name, "status": "failed", "error_message": error.user_message, "page_count": 0}
            )
    return results


def _make_progress_bar(name: str) -> Callable[[float, str], None]:
    """Show a progress bar for one file and return the callback that moves it."""
    bar = st.progress(0.0, text=name)

    def update(value: float, message: str) -> None:
        """Move the bar and show the current step."""
        bar.progress(value, text=f"{name}: {message}")

    return update


def _status_label(source: dict) -> str:
    """The words shown for a source's status."""
    labels = {
        "ready": ":green-badge[Ready]",
        "processing": ":blue-badge[Processing…]",
        "no_text": ":orange-badge[No text (scanned PDF)]",
    }
    return labels.get(source["status"], f":red-badge[Failed: {source['error_message']}]")


def _render_upload(user: dict, notebook_id: int) -> None:
    """The file picker and the button that adds the chosen files."""
    counter_key = f"uploader_counter_{notebook_id}"
    counter = session.get_ui_value(counter_key, 0)
    files = st.file_uploader(
        "Add PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        key=f"uploader_{notebook_id}_{counter}",
        max_upload_size=config.MAX_FILE_MB,
    )
    if st.button(
        "Add to notebook",
        disabled=not files,
        key=f"add_sources_{notebook_id}",
        type="primary",
        icon=":material/upload:",
        width="stretch",
    ):
        chosen = [(file.name, file.getvalue()) for file in files]
        results = process_uploads(user["id"], notebook_id, chosen, _make_progress_bar)
        session.set_ui_value(f"upload_results_{notebook_id}", results)
        session.set_ui_value(counter_key, counter + 1)
        st.rerun()


def _render_results(notebook_id: int) -> None:
    """Show what happened to the last uploaded files."""
    for result in session.get_ui_value(f"upload_results_{notebook_id}", []):
        name = result["file_name"]
        if result["status"] == "ready":
            st.success(f"{name}: ready ({result['page_count']} pages)")
        elif result["status"] == "no_text":
            st.warning(f"{name}: {result['error_message']}")
        else:
            st.error(f"{name}: {result['error_message']}")


def _render_source(user: dict, notebook_id: int, source: dict) -> None:
    """One source with its status and a Delete button that asks first."""
    source_id = source["id"]
    confirm_key = f"confirm_remove_{source_id}"
    with st.container(border=True, key=f"source_card_{source_id}"):
        st.markdown(f":material/description: **{source['file_name']}**")
        st.caption(f"{source['page_count']} pages · {_status_label(source)}")

        if not session.get_ui_value(confirm_key):
            if st.button("Delete", key=f"remove_{source_id}", type="tertiary", icon=":material/delete:"):
                session.set_ui_value(confirm_key, True)
                st.rerun()
            return
        yes_col, cancel_col = st.columns(2)
        if yes_col.button("Yes, remove", key=f"remove_yes_{source_id}", type="primary", width="stretch"):
            indexer.remove_source(user["id"], source_id)
            session.clear_ui_value(confirm_key)
            session.clear_ui_value(f"upload_results_{notebook_id}")
            st.rerun()
        if cancel_col.button("Cancel", key=f"remove_cancel_{source_id}", width="stretch"):
            session.clear_ui_value(confirm_key)
            st.rerun()


def render_sources_panel(user: dict, notebook_id: int) -> None:
    """Show the upload area, the last results and the list of sources."""
    _render_upload(user, notebook_id)
    _render_results(notebook_id)
    sources = list_sources(user["id"], notebook_id)
    if not sources:
        st.caption("No sources yet. Upload your course PDFs above.")
    for source in sources:
        _render_source(user, notebook_id, source)
