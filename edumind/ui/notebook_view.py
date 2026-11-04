"""Inside one notebook: sources on the left, chat in the middle, study tools on the right."""

import streamlit as st

from edumind.db.notebooks import get_notebook
from edumind.errors import EduMindError
from edumind.ui import chat_panel, session, sources_panel, tools_panel
from edumind.ui.safe import safe_render

PANEL_HEIGHT = 590  # pixels; short enough to fit a 1280x720 projector without page scrolling


def render_notebook_view(user: dict, notebook_id: int) -> None:
    """Show the notebook title and its three panels."""
    try:
        notebook = get_notebook(user["id"], notebook_id)
    except EduMindError as error:
        session.close_notebook()
        st.error(error.user_message)
        if st.button("Back to notebooks"):
            st.rerun()
        return

    with st.container(horizontal=True, vertical_alignment="center", gap="medium"):
        if st.button("← All notebooks", type="tertiary"):
            session.close_notebook()
            st.rerun()
        st.title(notebook["name"], icon=":material/menu_book:", width="content")

    left, middle, right = st.columns([1, 2, 1.2])
    with left.container(border=True, height=PANEL_HEIGHT):
        st.subheader("Sources", icon=":material/folder_open:", divider="blue")
        safe_render("Sources", sources_panel.render_sources_panel, user, notebook_id)
    with middle.container(border=True, height=PANEL_HEIGHT):
        st.subheader("Chat", icon=":material/forum:", divider="violet")
        safe_render("Chat", chat_panel.render_chat_panel, user, notebook_id)
    with right.container(border=True, height=PANEL_HEIGHT):
        st.subheader("Study tools", icon=":material/school:", divider="orange")
        safe_render("Study tools", tools_panel.render_tools_panel, user, notebook_id)
