"""The Summary tab in the Study tools panel."""

import streamlit as st

from edumind.db import study
from edumind.db.notebooks import get_notebook
from edumind.db.sources import list_sources
from edumind.errors import EduMindError
from edumind.rag import study_pdf, summarizer
from edumind.ui import session
from edumind.ui import pdf_dialog
from edumind.ui.components import render_clear_button

ALL_SOURCES = "All selected sources"
LENGTH_HELP = {
    "Short": "1-2 page PDF: headlines and main points, one line each. For a quick review before an exam.",
    "Detailed": "3-5 page PDF: explanations, definitions, examples and key terms. For learning the topic.",
}


def _generate(user: dict, notebook_id: int, chosen_id: int | None, length: str) -> None:
    """Write a summary of one source (or all selected sources) and save it."""
    source_ids = [chosen_id] if chosen_id else session.get_selected_source_ids(notebook_id)
    with st.spinner("Writing your summary… a detailed one can take a minute, or longer on EduMind Pro."):
        answer = summarizer.summarize(user["id"], notebook_id, source_ids, length, model=session.ai_model_id())
    scope = "source" if chosen_id else "notebook"
    summary_id = study.save_summary(user["id"], notebook_id, scope, source_ids, length, answer.text, answer.citations)
    _show_summary(notebook_id, summary_id)
    st.rerun()


def _show_summary(notebook_id: int, summary_id: int | None) -> None:
    """Open a summary under the table (None closes it). The table's row choice starts fresh."""
    if summary_id is None:
        session.clear_ui_value(f"summary_open_{notebook_id}")
    else:
        session.set_ui_value(f"summary_open_{notebook_id}", summary_id)
    session.set_ui_value(f"summary_table_{notebook_id}", session.get_ui_value(f"summary_table_{notebook_id}", 0) + 1)


def _covers(summary: dict, file_names: dict[int, str]) -> str:
    """What a summary covers: 'All sources' or the file's name."""
    if summary["scope"] == "source" and summary["source_ids"]:
        return file_names.get(summary["source_ids"][0], "Removed file")
    return "All sources"


def _summary_label(summary: dict, file_names: dict[int, str]) -> str:
    """'<YYYY-MM-DD HH:MM> · <Short/Detailed> · <what it covers>'."""
    when = summary["created_at"][:16].replace("T", " ")
    return f"{when} · {summary['length'].capitalize()} · {_covers(summary, file_names)}"


def _render_table(summaries: list[dict], file_names: dict[int, str], notebook_id: int) -> None:
    """The 'Your summaries' table. Clicking a row opens that summary under it."""
    st.markdown("**Your summaries**")
    rows = [
        {
            "Date": summary["created_at"][5:16].replace("T", " "),
            "Length": summary["length"].capitalize(),
            "Covers": _covers(summary, file_names),
        }
        for summary in summaries
    ]
    version = session.get_ui_value(f"summary_table_{notebook_id}", 0)
    event = st.dataframe(
        rows, hide_index=True, on_select="rerun", selection_mode="single-row",
        key=f"summary_table_{notebook_id}_{version}", width="stretch",
        column_config={"Date": st.column_config.TextColumn(width=82), "Length": st.column_config.TextColumn(width=62)},
    )
    if event.selection.rows:
        session.set_ui_value(f"summary_open_{notebook_id}", summaries[event.selection.rows[0]]["id"])
    elif session.get_ui_value(f"summary_open_{notebook_id}") is None:
        st.caption("Click a row to open the summary and download it as a PDF.")


def _render_open_summary(summary: dict, label: str, notebook_name: str, notebook_id: int) -> None:
    """The opened summary: what it is, Download PDF and Close, the text, and its sources folded away."""
    with st.container(border=True, key=f"open_summary_{summary['id']}"):
        st.caption(label)
        _render_download(summary, notebook_name)
        if st.button("Close", key=f"summary_close_{summary['id']}", type="tertiary", icon=":material/close:"):
            _show_summary(notebook_id, None)
            st.rerun()
        st.markdown(summary["content"])
        if summary["citations"]:
            with st.expander(f"Sources · {len(summary['citations'])} pages", icon=":material/format_quote:"):
                for citation in summary["citations"]:
                    if st.button(
                        f"{citation.file_name} — page {citation.page_number}",
                        key=f"summary_cite_{summary['id']}_{citation.number}",
                        type="tertiary", icon=":material/ink_highlighter:",
                    ):
                        pdf_dialog.open_citation(citation)


def _pdf_file_name(notebook_name: str, summary: dict) -> str:
    """A safe download name such as 'Databases_short_summary.pdf'."""
    safe_name = "".join(c if c.isalnum() else "_" for c in notebook_name).strip("_") or "EduMind"
    return f"{safe_name}_{summary['length']}_summary.pdf"


def _render_download(summary: dict, notebook_name: str) -> None:
    """A Download PDF button. The PDF is only built when the student clicks it."""
    st.download_button(
        "Download PDF",
        data=lambda: study_pdf.build_summary_pdf(
            summary["content"], summary["length"], notebook_name, summary["created_at"]
        ),
        file_name=_pdf_file_name(notebook_name, summary),
        mime="application/pdf",
        key=f"summary_pdf_{summary['id']}",
        icon=":material/download:",
        type="primary",
        width="stretch",
        on_click="ignore",
    )


def render_summary_tool(user: dict, notebook_id: int) -> None:
    """Show the summary options, the table of summaries and the one that is open."""
    sources = list_sources(user["id"], notebook_id)
    ready = [source for source in sources if source["status"] == "ready"]
    if not ready:
        st.info("Upload a PDF to create a summary.")
        return

    file_names = {source["id"]: source["file_name"] for source in sources}
    chosen_id = st.selectbox(
        "Summarize",
        [None] + [source["id"] for source in ready],
        format_func=lambda source_id: file_names[source_id] if source_id else ALL_SOURCES,
        key=f"summary_source_{notebook_id}",
    )
    length = st.segmented_control(
        "Length", ["Short", "Detailed"], default="Short", required=True, key=f"summary_length_{notebook_id}"
    )
    st.caption(LENGTH_HELP[length])
    if st.button(
        "Generate summary",
        key=f"summary_generate_{notebook_id}",
        type="primary",
        icon=":material/summarize:",
        width="stretch",
    ):
        try:
            _generate(user, notebook_id, chosen_id, length.lower())
        except EduMindError as error:
            st.error(error.user_message)

    summaries = study.list_summaries(user["id"], notebook_id)
    if not summaries:
        return
    render_clear_button(
        "Clear summaries",
        "Clear all summaries in this notebook? This can't be undone.",
        f"summaries_{notebook_id}",
        lambda: study.clear_summaries(user["id"], notebook_id),
    )
    notebook_name = get_notebook(user["id"], notebook_id)["name"]
    _render_table(summaries, file_names, notebook_id)
    open_id = session.get_ui_value(f"summary_open_{notebook_id}")
    opened = next((summary for summary in summaries if summary["id"] == open_id), None)
    if opened:
        _render_open_summary(opened, _summary_label(opened, file_names), notebook_name, notebook_id)
