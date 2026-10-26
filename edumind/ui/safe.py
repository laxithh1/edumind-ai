"""safe_render() wraps every screen section so an error never crashes the app."""

from typing import Any, Callable

import streamlit as st

from edumind.errors import EduMindError, log_error


def safe_render(section_name: str, fn: Callable[..., Any], *args: Any, **kwargs: Any) -> None:
    """Run fn. Show a friendly error on screen instead of a traceback if it fails."""
    try:
        fn(*args, **kwargs)
    except EduMindError as error:
        st.error(error.user_message)
    except Exception as exc:  # st.rerun()/st.stop() are not Exceptions, so they pass through
        log_error(section_name, "Unexpected error", exc)
        st.error(f"Something went wrong in {section_name}. Details were printed in the terminal.")
