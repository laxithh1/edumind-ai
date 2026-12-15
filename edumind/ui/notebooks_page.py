"""Notebooks screen: the home page after login, with one notebook per course."""

import streamlit as st

from datetime import datetime

from edumind.db import notebooks
from edumind.db.study import get_study_stats
from edumind.errors import EduMindError
from edumind.rag import indexer
from edumind.ui import session, style


def render_notebooks_page(user: dict) -> None:
    """Show the welcome banner, the study numbers, the new notebook form and the student's notebooks."""
    with st.container(key="home_hero"):
        st.html('<span class="hero-kicker">✦ Your AI study space</span>')
        st.header(f"{_greeting()}, {user['first_name']}")
        st.caption("What are we studying today? Open a course notebook, or start a new one.")
        style.render_home_hero_art()
    _render_stats(user)
    st.subheader("Your notebooks")
    with st.container(key="new_notebook_box"):
        _render_new_notebook_form(user)

    items = notebooks.list_notebooks(user["id"])
    if not items:
        st.info('No notebooks yet. Create one for each course, for example "Databases".')
        return
    columns = st.columns(3)
    for position, notebook in enumerate(items):
        with columns[position % 3]:
            _render_card(user, notebook, position)


def _greeting() -> str:
    """Good morning, afternoon or evening, from the server's clock."""
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    return "Good afternoon" if hour < 18 else "Good evening"


def _render_stats(user: dict) -> None:
    """Four small cards with the student's study numbers."""
    stats = get_study_stats(user["id"])
    average = "–" if stats["average_score"] is None else f"{stats['average_score']}%"
    cards = [
        ("Notebooks", stats["notebooks"], ":material/menu_book:"),
        ("PDFs ready", stats["sources"], ":material/description:"),
        ("Questions asked", stats["questions"], ":material/forum:"),
        ("Average quiz score", average, ":material/emoji_events:"),
    ]
    with st.container(horizontal=True, gap="medium", key="stats_row"):
        for label, value, icon in cards:
            st.metric(label, value, icon=icon, border=True)


def _render_new_notebook_form(user: dict) -> None:
    """Form that creates a notebook."""
    with st.form("new_notebook", clear_on_submit=True):
        name_col, button_col = st.columns([5, 1], vertical_alignment="bottom")
        name = name_col.text_input("Notebook name", placeholder="e.g. Databases", key="new_notebook_name")
        submitted = button_col.form_submit_button(
            "Create", type="primary", icon=":material/add:", width="stretch"
        )
    if submitted:
        try:
            notebooks.create_notebook(user["id"], name)
        except EduMindError as error:
            st.error(error.user_message)
            return
        st.rerun()


def _render_card(user: dict, notebook: dict, position: int) -> None:
    """One notebook card with a colored cover and its Open, Rename and Delete buttons."""
    notebook_id = notebook["id"]
    with st.container(border=True, key=f"nbcard_{notebook_id}"):
        style.render_notebook_cover(position)
        st.markdown(f"**{notebook['name']}**")
        count = notebook["source_count"]
        st.caption(f"{count} {'source' if count == 1 else 'sources'} · updated {notebook['updated_at'][:10]}")

        if st.button("Open", key=f"open_{notebook_id}", type="primary", width="stretch"):
            session.open_notebook(notebook_id)
            st.rerun()
        rename_col, delete_col = st.columns(2)
        if rename_col.button(
            "Rename", key=f"rename_{notebook_id}", type="tertiary", icon=":material/edit:", width="stretch"
        ):
            session.set_ui_value(f"renaming_{notebook_id}", True)
            st.rerun()
        if delete_col.button(
            "Delete", key=f"delete_{notebook_id}", type="tertiary", icon=":material/delete:", width="stretch"
        ):
            session.set_ui_value(f"deleting_{notebook_id}", True)
            st.rerun()

        if session.get_ui_value(f"renaming_{notebook_id}"):
            _render_rename_form(user, notebook)
        if session.get_ui_value(f"deleting_{notebook_id}"):
            _render_delete_confirm(user, notebook)


def _render_rename_form(user: dict, notebook: dict) -> None:
    """Small form with the current name, Save and Cancel."""
    notebook_id = notebook["id"]
    with st.form(f"rename_form_{notebook_id}"):
        new_name = st.text_input("New name", value=notebook["name"], key=f"rename_name_{notebook_id}")
        save_col, cancel_col = st.columns(2)
        saved = save_col.form_submit_button("Save", type="primary", width="stretch")
        cancelled = cancel_col.form_submit_button("Cancel", width="stretch")
    if saved:
        try:
            notebooks.rename_notebook(user["id"], notebook_id, new_name)
        except EduMindError as error:
            st.error(error.user_message)
            return
    if saved or cancelled:
        session.clear_ui_value(f"renaming_{notebook_id}")
        st.rerun()


def _render_delete_confirm(user: dict, notebook: dict) -> None:
    """Ask before deleting, because it removes everything inside the notebook."""
    notebook_id = notebook["id"]
    st.warning(
        f"Delete '{notebook['name']}' and all its files, chats, summaries and quizzes? This can't be undone."
    )
    yes_col, cancel_col = st.columns(2)
    if yes_col.button("Yes, delete", key=f"delete_yes_{notebook_id}", type="primary", width="stretch"):
        indexer.delete_notebook_data(user["id"], notebook_id)
        session.clear_ui_value(f"deleting_{notebook_id}")
        st.rerun()
    if cancel_col.button("Cancel", key=f"delete_cancel_{notebook_id}", width="stretch"):
        session.clear_ui_value(f"deleting_{notebook_id}")
        st.rerun()
