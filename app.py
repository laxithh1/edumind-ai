"""EduMind AI entry point. Run with: streamlit run app.py"""

import streamlit as st

from edumind import config
from edumind.db.connection import init_db
from edumind.ui import session, style
from edumind.ui.auth_page import render_auth_page
from edumind.ui.notebook_view import render_notebook_view
from edumind.ui.notebooks_page import render_notebooks_page
from edumind.ui.safe import safe_render

st.set_page_config(
    page_title="EduMind AI",
    page_icon=str(style.FAVICON),
    layout="wide",
    # The three notebook panels need the room; the sidebar can still be opened by hand.
    initial_sidebar_state="collapsed" if session.get_open_notebook() is not None else "expanded",
)
style.apply_theme()


@st.cache_resource
def setup(data_folder: str) -> bool:
    """Create the data folders and database tables once per server (and per data folder)."""
    config.ensure_dirs()
    init_db()
    return True


def main() -> None:
    """Show the login screen, the notebooks list, or an open notebook."""
    safe_render("Setup", setup, str(config.data_dir()))

    if not session.is_logged_in():
        safe_render("Login", render_auth_page)
        return

    user = session.current_user()
    style.render_app_logo()
    with st.sidebar:
        st.caption("Answers only from your own course files.")
        st.space("small")
        st.markdown(f":material/person: Logged in as {user['first_name']}")
        if config.demo_mode():
            st.caption("Demo mode: chat, summaries and quizzes are pre-written.")
        if st.button("Log out", icon=":material/logout:", width="stretch"):
            session.logout()
            st.rerun()

    notebook_id = session.get_open_notebook()
    if notebook_id is not None:
        safe_render("Notebook", render_notebook_view, user, notebook_id)
    else:
        safe_render("Notebooks", render_notebooks_page, user)


main()
