"""The Summary tab in the Study tools panel."""

import streamlit as st

from edumind.db import study
from edumind.db.notebooks import get_notebook
from edumind.db.sources import list_sources
from edumind.errors import EduMindError
from edumind.rag import summarizer, summary_pdf
from edumind.ui import session
from edumind.ui.components import citation_line, render_answer, render_clear_button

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
    study.save_summary(user["id"], notebook_id, scope, source_ids, length, answer.text, answer.citations)
    st.rerun()


def _summary_label(summary: dict, file_names: dict[int, str]) -> str:
    """Label of an older summary: '<YYYY-MM-DD HH:MM> · <Short/Detailed> · <what it covers>'."""
    covers = "All sources"
    if summary["scope"] == "source" and summary["source_ids"]:
        covers = file_names.get(summary["source_ids"][0], "Removed file")
    when = summary["created_at"][:16].replace("T", " ")
    return f"{when} · {summary['length'].capitalize()} · {covers}"


def _pdf_file_name(notebook_name: str, summary: dict) -> str:
    """A safe download name such as 'Databases_short_summary.pdf'."""
    safe_name = "".join(c if c.isalnum() else "_" for c in notebook_name).strip("_") or "EduMind"
    return f"{safe_name}_{summary['length']}_summary.pdf"


def _render_download(summary: dict, notebook_name: str) -> None:
    """A Download PDF button. The PDF is only built when the student clicks it."""
    st.download_button(
        "Download PDF",
        data=lambda: summary_pdf.build_summary_pdf(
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
    """Show the summary options, the newest summary and the older ones."""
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
    _render_download(summaries[0], notebook_name)
    render_answer(summaries[0]["content"], summaries[0]["citations"], key=f"summary_{summaries[0]['id']}")
    if len(summaries) > 1:
        st.markdown("**Previous summaries**")
    for summary in summaries[1:]:
        with st.expander(_summary_label(summary, file_names)):
            _render_download(summary, notebook_name)
            st.markdown(summary["content"])
            if summary["citations"]:  # expanders can't hold the citation expanders
                st.caption(citation_line(summary["citations"]))
