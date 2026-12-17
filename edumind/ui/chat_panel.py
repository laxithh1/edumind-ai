"""The Chat panel (middle column): questions and cited answers."""

import streamlit as st

from edumind import config
from edumind.db.chats import add_message, clear_messages, list_messages
from edumind.db.sources import count_ready_sources
from edumind.errors import EduMindError
from edumind.rag import answerer
from edumind.ui import session, style
from edumind.ui.components import render_answer, render_clear_button


AVATARS = {"user": ":material/person:", "assistant": str(style.FAVICON)}
HISTORY_HEIGHT = 331  # pixels; leaves room for the Clear chat button, the model picker and the question box


def _render_message(message: dict) -> None:
    """One saved message in a chat bubble. The container's key lets the design style each side."""
    side = "user" if message["role"] == "user" else "bot"
    with st.container(key=f"bubble_{side}_{message['id']}"):
        with st.chat_message(message["role"], avatar=AVATARS[message["role"]]):
            if message["role"] == "user":
                st.markdown(message["content"])
            else:
                found = message["content"] != answerer.NOT_FOUND_TEXT
                render_answer(message["content"], message["citations"], key=f"message_{message['id']}", found=found)


def _ask(user: dict, notebook_id: int, question: str, history: list[dict]) -> None:
    """Save the question, get the answer (the AI sees the chat so far), save it and show the updated chat."""
    message_id = add_message(user["id"], notebook_id, "user", question)
    with st.container(key=f"bubble_user_{message_id}"), st.chat_message("user", avatar=AVATARS["user"]):
        st.markdown(question)
    with st.spinner("Searching your sources…"):
        answer = answerer.answer_question(
            user["id"], notebook_id, question,
            source_ids=session.get_selected_source_ids(notebook_id),
            history=history,
            model=session.chat_model_id(),
        )
    add_message(user["id"], notebook_id, "assistant", answer.text, answer.citations)
    st.rerun()


def _render_model_picker(notebook_id: int) -> None:
    """Let the student pick EduMind Flash (fast) or EduMind Pro (stronger) for the next answers."""
    picked = st.segmented_control(
        "Model",
        list(config.CHAT_MODELS),
        default=session.get_chat_model(),
        required=True,
        key=f"chat_model_{notebook_id}",
        label_visibility="collapsed",
        help="Flash answers fast. Pro thinks harder and is better at tricky questions.",
    )
    session.set_chat_model(picked)


def render_chat_panel(user: dict, notebook_id: int) -> None:
    """Show the saved conversation and the question box."""
    has_sources = count_ready_sources(user["id"], notebook_id) > 0
    if not has_sources:
        st.info("Upload a PDF to start asking questions.")

    messages = list_messages(user["id"], notebook_id)
    if messages:
        render_clear_button(
            "Clear chat",
            "Clear all messages in this notebook? This can't be undone.",
            f"chat_{notebook_id}",
            lambda: clear_messages(user["id"], notebook_id),
        )
    history = st.container(height=HISTORY_HEIGHT, border=False, key="chat_history", autoscroll=True)
    with history:
        if not messages:
            st.caption("Ask anything about your files. Every answer shows the page it came from.")
        for message in messages:
            _render_message(message)

    _render_model_picker(notebook_id)
    question = st.chat_input(
        "Ask a question about your sources",
        key=f"chat_{notebook_id}",
        disabled=not has_sources,
        submit_mode="disable",
    )
    if question:
        with history:
            try:
                _ask(user, notebook_id, question, messages)
            except EduMindError as error:
                st.error(error.user_message)
