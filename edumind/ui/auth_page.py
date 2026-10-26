"""Login screen. Temporary stub: the real screen comes in T-14."""

import streamlit as st

from edumind import config
from edumind.ui import session


def render_auth_page() -> None:
    """Show the login stub with a button that logs in a test user."""
    st.title(config.APP_NAME)
    st.info("Login screen coming in T-14.")
    if st.button("Continue as test user (temporary)"):
        session.login_user({"id": 1, "first_name": "Test", "email": "test@example.com"})
        st.rerun()
