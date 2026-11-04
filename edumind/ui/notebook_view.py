"""Inside one notebook: sources on the left, chat in the middle, study tools on the right."""

import streamlit as st

from edumind.db.notebooks import get_notebook
from edumind.errors import EduMindError
from edumind.ui import chat_panel, session, sources_panel, tools_panel
from edumind.ui.safe import safe_render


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

    if st.button("← All notebooks"):
        session.close_notebook()
        st.rerun()
    st.title(notebook["name"])

    left, middle, right = st.columns([1, 2, 1.2], gap="large")
    with left:
        st.subheader("Sources")
        safe_render("Sources", sources_panel.render_sources_panel, user, notebook_id)
    with middle:
        st.subheader("Chat")
        safe_render("Chat", chat_panel.render_chat_panel, user, notebook_id)
    with right:
        st.subheader("Study tools")
        safe_render("Study tools", tools_panel.render_tools_panel, user, notebook_id)
