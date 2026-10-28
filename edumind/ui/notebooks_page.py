"""Notebooks list screen. Temporary stub: the real screen comes in T-19."""

import streamlit as st

from edumind.ui import session


def render_notebooks_page(user: dict) -> None:
    """Show a greeting and a button that opens a demo notebook."""
    st.header(f"Hi {user['first_name']}")
    st.info("Notebooks screen coming in T-19.")
    if st.button("Open demo notebook (temporary)"):
        session.open_notebook(1)
        st.rerun()
