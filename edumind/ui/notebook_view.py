"""Inside one notebook: sources on the left, chat in the middle, study tools on the right."""

import streamlit as st

from edumind.db.notebooks import get_notebook
from edumind.errors import EduMindError
from edumind.ui import chat_panel, session, sources_panel, tools_panel
from edumind.ui.components import render_model_picker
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

    with st.container(horizontal=True, vertical_alignment="center", gap="medium", key="page_head"):
        if st.button("← All notebooks", type="tertiary"):
            session.close_notebook()
            st.rerun()
        st.title(notebook["name"], width="content")
        st.space("stretch")  # pushes the model picker to the right edge
        safe_render("Model picker", render_model_picker, notebook_id)

    left, middle, right = st.columns([1, 2.5, 1.2], gap="small")
    with left.container(border=True, height=PANEL_HEIGHT, key="panel_sources"):
        st.subheader("Sources", icon=":material/folder_open:")
        safe_render("Sources", sources_panel.render_sources_panel, user, notebook_id)
    with middle.container(border=True, height=PANEL_HEIGHT, key="panel_chat"):
        st.subheader("Chat", icon=":material/forum:")
        safe_render("Chat", chat_panel.render_chat_panel, user, notebook_id)
    with right.container(border=True, height=PANEL_HEIGHT, key="panel_tools"):
        st.subheader("Study tools", icon=":material/school:")
        safe_render("Study tools", tools_panel.render_tools_panel, user, notebook_id)
