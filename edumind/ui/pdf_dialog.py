"""The PDF viewer window that opens from a citation."""

import streamlit as st

from edumind.models import Citation
from edumind.rag import pdf_viewer
from edumind.ui import session
from edumind.ui.safe import safe_render

PAGE_KEY = "pdf_viewer_page"


def _render_viewer(user: dict, notebook_id: int, citation: Citation) -> None:
    """The toolbar and the current page. The cited passage is highlighted on its page."""
    path = pdf_viewer.find_source_path(user["id"], notebook_id, citation.file_name)
    total = pdf_viewer.page_count(path)
    current = session.get_ui_value(PAGE_KEY, citation.page_number)
    on_cited_page = current == citation.page_number

    st.markdown(f":red[:material/picture_as_pdf:] **{citation.file_name}**")
    previous_col, label_col, next_col = st.columns([1, 2, 1], vertical_alignment="center")
    if previous_col.button("Previous", icon=":material/chevron_left:", disabled=current <= 1, width="stretch"):
        session.set_ui_value(PAGE_KEY, current - 1)
        st.rerun(scope="fragment")
    label_col.markdown(f"Page {current} of {total}", text_alignment="center")
    if next_col.button("Next", icon=":material/chevron_right:", disabled=current >= total, width="stretch"):
        session.set_ui_value(PAGE_KEY, current + 1)
        st.rerun(scope="fragment")

    # Only the lines that back up the answer are highlighted (older citations: the whole passage).
    passage = citation.text if on_cited_page else None
    picture = pdf_viewer.render_page(path, current, passage, citation.highlight)
    st.image(picture, width="stretch", alt=f"Page {current} of {citation.file_name}")

    if on_cited_page and citation.highlight == "":
        st.caption(":material/image: Nothing is highlighted: the part this answer used may be a picture or diagram on this page.")
    elif on_cited_page:
        st.caption(":orange[:material/ink_highlighter:] The highlighted text is the part of the page this answer used.")
    elif st.button(f"Back to the cited page ({citation.page_number})", icon=":material/undo:"):
        session.set_ui_value(PAGE_KEY, citation.page_number)
        st.rerun(scope="fragment")
    st.download_button(
        "Download this PDF with the highlight",
        pdf_viewer.highlighted_pdf(path, citation.page_number, citation.text, citation.highlight),
        file_name=f"highlighted_{citation.file_name}",
        mime="application/pdf",
        icon=":material/download:",
        on_click="ignore",
    )


@st.dialog("Source PDF", width="large")
def show_pdf(user: dict, notebook_id: int, citation: Citation) -> None:
    """Open the viewer window on the cited page."""
    safe_render("PDF viewer", _render_viewer, user, notebook_id, citation)


def open_citation(citation: Citation) -> None:
    """Start the viewer on the citation's page, in the notebook that is open."""
    session.set_ui_value(PAGE_KEY, citation.page_number)
    show_pdf(session.current_user(), session.get_open_notebook(), citation)
