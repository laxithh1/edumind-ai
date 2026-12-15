"""EduMind AI entry point. Run with: streamlit run app.py"""

import streamlit as st

from edumind import config
from edumind.db.connection import init_db
from edumind.ui import session, style
from edumind.ui.auth_page import log_out, render_auth_page, sync_google_login
from edumind.ui.help_page import render_help_page
from edumind.ui.notebook_view import render_notebook_view
from edumind.ui.notebooks_page import render_notebooks_page
from edumind.ui.safe import safe_render
from edumind.ui.settings_page import render_settings_page
from edumind.ui.topbar import render_topbar

st.set_page_config(
    page_title="EduMind AI",
    page_icon=str(style.FAVICON),
    layout="wide",
    # Navigation lives in the top bar; the sidebar is a small extra menu that starts closed.
    initial_sidebar_state="collapsed",
)
style.apply_theme()


@st.cache_resource
def setup(data_folder: str) -> bool:
    """Create the data folders and database tables once per server (and per data folder)."""
    config.ensure_dirs()
    init_db()
    return True


def main() -> None:
    """Show the login screen, or the top bar and the chosen page."""
    safe_render("Setup", setup, str(config.data_dir()))

    safe_render("Google sign-in", sync_google_login)
    if not session.is_logged_in():
        safe_render("Login", render_auth_page)
        return

    user = session.current_user()
    safe_render("Top bar", render_topbar, user)
    with st.sidebar:
        st.caption("Answers only from your own course files.")
        st.space("small")
        st.markdown(f":material/person: Logged in as {user['first_name']}")
        if st.button("Log out", icon=":material/logout:", width="stretch", key="sidebar_logout"):
            log_out()
            st.rerun()

    notebook_id = session.get_open_notebook()
    page = session.get_page()
    if notebook_id is not None:
        safe_render("Notebook", render_notebook_view, user, notebook_id)
    elif page == "settings":
        safe_render("Settings", render_settings_page, user)
    elif page == "help":
        safe_render("Help", render_help_page)
    else:
        safe_render("Notebooks", render_notebooks_page, user)


main()
