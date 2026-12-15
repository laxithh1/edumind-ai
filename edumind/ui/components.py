"""Small pieces of screen shared by the chat, summary and quiz panels."""

import streamlit as st

from edumind.models import Citation
from edumind.ui import pdf_dialog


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
