"""Small pieces of screen shared by the chat, summary and quiz panels."""

import streamlit as st

from edumind.models import Citation


def citation_line(citations: list[Citation]) -> str:
    """One line listing every citation, like 'Sources: [1] sample.pdf p. 5 · [2] …'."""
    parts = [f":violet[[{c.number}]] {c.file_name} p. {c.page_number}" for c in citations]
    return "Sources: " + " · ".join(parts)


def render_citations(citations: list[Citation]) -> None:
    """Show the citations line and one expander per citation with the passage text."""
    if not citations:
        return
    st.caption(citation_line(citations))
    for citation in citations:
        label = f"[{citation.number}] {citation.file_name} — page {citation.page_number}"
        with st.expander(label, icon=":material/format_quote:"):
            st.write(citation.text)


def render_answer(content: str, citations: list[Citation], found: bool = True) -> None:
    """Show an answer, or an info box when it wasn't found, then its citations."""
    if found:
        st.markdown(content)
    else:
        st.info(content, icon=":material/search_off:")
    render_citations(citations)
