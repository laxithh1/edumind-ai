"""The Study tools panel (right column): Summary and Quiz tabs."""

import streamlit as st

from edumind.ui import quiz_tool, summary_tool
from edumind.ui.safe import safe_render


def render_tools_panel(user: dict, notebook_id: int) -> None:
    """Show the Summary and Quiz tabs."""
    summary_tab, quiz_tab = st.tabs(["Summary", "Quiz"])  # labels stay plain: tests look them up
    with summary_tab:
        safe_render("Summary", summary_tool.render_summary_tool, user, notebook_id)
    with quiz_tab:
        safe_render("Quiz", quiz_tool.render_quiz_tool, user, notebook_id)
