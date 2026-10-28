"""Inside one notebook. Temporary stub: the real three-panel layout comes in T-20."""

import streamlit as st

from edumind.errors import EduMindError
from edumind.ui import session


def render_notebook_view(user: dict, notebook_id: int) -> None:
    """Show a back button and a button that tests the error handling."""
    if st.button("← All notebooks"):
        session.close_notebook()
        st.rerun()
    st.info("Notebook screen coming in T-20.")
    if st.button("Test error handling (temporary)"):
        raise EduMindError("This is a test error.", "notebook_view")
