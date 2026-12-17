"""Helpers over st.session_state. Other UI files use these instead of reading keys directly."""

from typing import Any

import streamlit as st

from edumind import config

PREFIX = "edumind_"
USER_KEY = PREFIX + "user"
NOTEBOOK_KEY = PREFIX + "open_notebook"


def login_user(user: dict) -> None:
    """Remember the logged-in student (a dict with id, first_name, email)."""
    st.session_state[USER_KEY] = user


def logout() -> None:
    """Forget everything EduMind stored in the session."""
    for key in list(st.session_state.keys()):
        if str(key).startswith(PREFIX):
            del st.session_state[key]


def is_logged_in() -> bool:
    """True when a student is logged in."""
    return st.session_state.get(USER_KEY) is not None


def current_user() -> dict | None:
    """The logged-in student, or None."""
    return st.session_state.get(USER_KEY)


def open_notebook(notebook_id: int) -> None:
    """Remember which notebook is open."""
    st.session_state[NOTEBOOK_KEY] = notebook_id


def close_notebook() -> None:
    """Go back to the notebooks list."""
    st.session_state.pop(NOTEBOOK_KEY, None)


def get_open_notebook() -> int | None:
    """The id of the open notebook, or None."""
    return st.session_state.get(NOTEBOOK_KEY)


def _selected_key(notebook_id: int) -> str:
    """Session key for the selected sources of one notebook."""
    return f"{PREFIX}selected_sources_{notebook_id}"


def get_selected_source_ids(notebook_id: int) -> list[int] | None:
    """The chosen source ids for a notebook. None means "use all sources"."""
    return st.session_state.get(_selected_key(notebook_id))


def set_selected_source_ids(notebook_id: int, ids: list[int] | None) -> None:
    """Save the chosen source ids for a notebook (None = all sources)."""
    st.session_state[_selected_key(notebook_id)] = ids


def get_ui_value(key: str, default: Any = None) -> Any:
    """Read a small piece of screen state, such as an open "confirm delete" box."""
    return st.session_state.get(PREFIX + "ui_" + key, default)


def set_ui_value(key: str, value: Any) -> None:
    """Save a small piece of screen state."""
    st.session_state[PREFIX + "ui_" + key] = value


def clear_ui_value(key: str) -> None:
    """Remove a small piece of screen state."""
    st.session_state.pop(PREFIX + "ui_" + key, None)


CHAT_MODEL_KEY = PREFIX + "chat_model"


def get_chat_model() -> str:
    """The model name the student picked for the chat, such as "EduMind Pro"."""
    name = st.session_state.get(CHAT_MODEL_KEY)
    return name if name in config.CHAT_MODELS else config.DEFAULT_CHAT_MODEL


def set_chat_model(name: str) -> None:
    """Remember the student's chat model. Unknown names fall back to the default."""
    st.session_state[CHAT_MODEL_KEY] = name if name in config.CHAT_MODELS else config.DEFAULT_CHAT_MODEL


def chat_model_id() -> str:
    """The DeepSeek model behind the picked name, such as "deepseek-v4-pro"."""
    return config.CHAT_MODELS[get_chat_model()]


PAGE_KEY = PREFIX + "page"
PAGES = ("home", "settings", "help")


def get_page() -> str:
    """The page picked in the top bar: home, settings or help."""
    return st.session_state.get(PAGE_KEY, "home")


def go_to(page: str) -> None:
    """Open a page from the top bar. Leaving home also closes any open notebook."""
    st.session_state[PAGE_KEY] = page if page in PAGES else "home"
    close_notebook()
