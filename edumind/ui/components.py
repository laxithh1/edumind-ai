"""Small pieces of screen shared by the chat, summary and quiz panels."""

from typing import Callable

import streamlit as st

from edumind import config
from edumind.models import Citation
from edumind.ui import pdf_dialog, session


def citation_line(citations: list[Citation]) -> str:
    """One line listing every citation, like 'Sources: [1] sample.pdf p. 5 · [2] …'."""
    parts = [f":yellow-background[**{c.number}**] {c.file_name} p. {c.page_number}" for c in citations]
    return "Sources: " + " · ".join(parts)


def render_citations(citations: list[Citation], key: str) -> None:
    """Show the citations line, then each passage and a button that opens its PDF page.

    key must be unique on the screen, for example "message_12".
    """
    if not citations:
        return
    st.caption(citation_line(citations))
    for citation in citations:
        label = f"[{citation.number}] {citation.file_name} — page {citation.page_number}"
        with st.container(horizontal=True, gap="small", key=f"citation_{key}_{citation.number}"):
            with st.expander(label, icon=":material/format_quote:"):
                st.write(citation.text)
            if st.button(
                f"Open PDF at page {citation.page_number}",
                key=f"open_pdf_{key}_{citation.number}",
                type="tertiary",
                icon=":material/ink_highlighter:",
            ):
                pdf_dialog.open_citation(citation)


def render_answer(content: str, citations: list[Citation], key: str, found: bool = True) -> None:
    """Show an answer, or an info box when it wasn't found, then its citations."""
    if found:
        st.markdown(content)
    else:
        st.info(content, icon=":material/search_off:")
    render_citations(citations, key)


def render_clear_button(label: str, warning: str, key: str, on_clear: Callable[[], object]) -> None:
    """A small button that asks first, then runs on_clear. key must be unique on the screen."""
    confirm_key = f"confirm_clear_{key}"
    if not session.get_ui_value(confirm_key):
        if st.button(label, key=f"clear_{key}", type="tertiary", icon=":material/delete_sweep:"):
            session.set_ui_value(confirm_key, True)
            st.rerun()
        return
    st.warning(warning)
    yes_col, cancel_col = st.columns(2)
    if yes_col.button("Yes, clear", key=f"clear_yes_{key}", type="primary", width="stretch"):
        on_clear()
        session.clear_ui_value(confirm_key)
        st.rerun()
    if cancel_col.button("Cancel", key=f"clear_cancel_{key}", width="stretch"):
        session.clear_ui_value(confirm_key)
        st.rerun()


def render_model_picker(notebook_id: int) -> None:
    """EduMind Flash (fast) or EduMind Pro (stronger), used by the chat, summaries and quizzes."""
    picked = st.segmented_control(
        "AI model",
        list(config.AI_MODELS),
        default=session.get_ai_model(),
        required=True,
        key=f"ai_model_{notebook_id}",
        label_visibility="collapsed",
        help="Used for the chat, summaries and quizzes. Flash is fast. Pro thinks harder and handles tricky material better.",
    )
    session.set_ai_model(picked)
