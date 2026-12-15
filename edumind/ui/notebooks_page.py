"""Notebooks screen: the home page after login, with one notebook per course."""

from datetime import datetime
from html import escape

import streamlit as st

from edumind.db import notebooks
from edumind.db.study import get_study_stats
from edumind.errors import EduMindError
from edumind.rag import indexer
from edumind.ui import session, style

COLUMNS = 3
QUIZZES_BEFORE_SCORE = 3  # show the average quiz score only once it means something


def render_notebooks_page(user: dict) -> None:
    """Show the title with the study numbers, the notebook cards and the quiz prompt."""
    stats = get_study_stats(user["id"])
    with st.container(horizontal=True, vertical_alignment="bottom", key="home_head"):
        with st.container(key="home_title"):
            st.caption(f"{_greeting()}, {user['first_name']}")
            st.subheader("Your notebooks")
        st.html(_stats_html(stats), width="content")

    items = notebooks.list_notebooks(user["id"])
    columns = st.columns(COLUMNS, gap="medium")
    with columns[0]:
        _render_new_notebook_card(user)
    for position, notebook in enumerate(items, start=1):
        with columns[position % COLUMNS]:
            _render_card(user, notebook, position - 1)
    if not items:
        st.info('No notebooks yet. Create one for each course, for example "Databases".')
        return
    _render_quiz_prompt(stats, items[0]["id"])


def _greeting() -> str:
    """Good morning, afternoon or evening, from the server's clock."""
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning"
    return "Good afternoon" if hour < 18 else "Good evening"


def _stats_html(stats: dict) -> str:
    """Three small numbers shown to the right of the title."""
    items = [(stats["notebooks"], "notebooks"), (stats["sources"], "PDFs ready"), (stats["questions"], "questions asked")]
    cells = "".join(f"<div><strong>{value}</strong>{label}</div>" for value, label in items)
    return f'<div class="home-stats">{cells}</div>'


def _render_new_notebook_card(user: dict) -> None:
    """The first card in the grid: a + mark and the form that creates a notebook."""
    with st.container(border=True, key="new_notebook_box"):
        st.html(
            '<div class="new-nb"><span class="new-nb-plus" aria-hidden="true">+</span>'
            "<b>New notebook</b><small>One per course works best</small></div>"
        )
        with st.form("new_notebook", clear_on_submit=True, border=False):
            name = st.text_input(
                "Notebook name", placeholder="e.g. Databases", key="new_notebook_name", label_visibility="collapsed"
            )
            submitted = st.form_submit_button("Create", width="stretch")
    if submitted:
        try:
            notebooks.create_notebook(user["id"], name)
        except EduMindError as error:
            st.error(error.user_message)
            return
        st.rerun()


def _render_quiz_prompt(stats: dict, latest_notebook_id: int) -> None:
    """A prompt to take a quiz, which becomes the average score after a few quizzes."""
    with st.container(border=True, horizontal=True, vertical_alignment="center", wrap=False, key="quiz_prompt"):
        st.html('<div class="qp-icon" aria-hidden="true">✓</div>', width="content")
        with st.container(key="quiz_prompt_text"):
            if stats["quizzes"] >= QUIZZES_BEFORE_SCORE:
                st.markdown(f"**Your quiz average: {stats['average_score']}%**")
                st.caption(f"From {stats['quizzes']} quizzes. Keep testing yourself to see it move.")
            else:
                st.markdown("**Test yourself**")
                st.caption(
                    f"Make a quiz from any notebook. Your average score shows up here after {QUIZZES_BEFORE_SCORE} quizzes."
                )
        if st.button("Start a quiz", key="start_quiz"):
            session.open_notebook(latest_notebook_id)
            st.rerun()


def _render_card(user: dict, notebook: dict, position: int) -> None:
    """One notebook card: a letter badge, the ⋯ menu, the name and the Open button."""
    notebook_id = notebook["id"]
    with st.container(border=True, key=f"nbcard_{notebook_id}"):
        with st.container(horizontal=True, vertical_alignment="top", key=f"nbcard_top_{notebook_id}"):
            letter = escape(notebook["name"][:1].upper() or "?")
            st.html(f'<div class="nb-badge c{position % style.COVER_COUNT}" aria-hidden="true">{letter}</div>', width="content")
            st.space("stretch")
            with st.popover("", icon=":material/more_horiz:", type="tertiary", key=f"nbmenu_{notebook_id}", help="Notebook options"):
                if st.button("Rename", key=f"rename_{notebook_id}", type="tertiary", icon=":material/edit:"):
                    session.set_ui_value(f"renaming_{notebook_id}", True)
                    st.rerun()
                if st.button("Delete", key=f"delete_{notebook_id}", type="tertiary", icon=":material/delete:"):
                    session.set_ui_value(f"deleting_{notebook_id}", True)
                    st.rerun()
        st.markdown(f"**{notebook['name']}**")
        count = notebook["source_count"]
        st.caption(f"{count} {'source' if count == 1 else 'sources'} · updated {_short_date(notebook['updated_at'])}")
        if st.button("Open", key=f"open_{notebook_id}", icon=":material/arrow_forward:", icon_position="right"):
            session.open_notebook(notebook_id)
            st.rerun()

        if session.get_ui_value(f"renaming_{notebook_id}"):
            _render_rename_form(user, notebook)
        if session.get_ui_value(f"deleting_{notebook_id}"):
            _render_delete_confirm(user, notebook)


def _short_date(iso_time: str) -> str:
    """'2026-12-13T…' becomes 'Dec 13'."""
    try:
        return datetime.fromisoformat(iso_time).strftime("%b %d").replace(" 0", " ")
    except ValueError:
        return iso_time[:10]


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
