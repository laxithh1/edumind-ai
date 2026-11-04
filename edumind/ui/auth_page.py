"""Login and sign-up screen. It only displays; the rules live in edumind/auth/service.py."""

import streamlit as st

from edumind import config
from edumind.auth.service import log_in, sign_up
from edumind.errors import EduMindError
from edumind.ui import session

FEATURES = (
    (":blue[:material/forum:]", "Ask questions", "Answers come only from your PDFs, with the exact file and page."),
    (":violet[:material/summarize:]", "Get summaries", "Turn a lecture or a whole course into revision notes."),
    (":orange[:material/quiz:]", "Test yourself", "Generate multiple-choice quizzes and track your scores."),
)


def render_auth_page() -> None:
    """Show what EduMind does next to the login and sign-up tabs."""
    st.space("large")
    _, intro, _, forms, _ = st.columns([0.5, 3, 0.4, 2.6, 0.5], vertical_alignment="center")
    with intro:
        _render_intro()
    with forms:
        with st.container(border=True):
            login_tab, signup_tab = st.tabs(["Log in", "Sign up"])
            with login_tab:
                _render_login_form()
            with signup_tab:
                _render_signup_form()


def _render_intro() -> None:
    """The app name, its one-line promise and its three features."""
    st.title(config.APP_NAME, icon=":material/school:")
    st.caption("Study from your own course files.")
    st.space("small")
    for icon, title, description in FEATURES:
        st.markdown(f"{icon} **{title}**")
        st.caption(description)


def _render_login_form() -> None:
    """Email and password form that logs an existing student in."""
    with st.form("login_form", border=False):
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        submitted = st.form_submit_button("Log in", type="primary", width="stretch")
    if submitted:
        try:
            user = log_in(email, password)
        except EduMindError as error:
            st.error(error.user_message)
            return
        session.login_user(user)
        st.rerun()


def _render_signup_form() -> None:
    """First name, email and password form that creates an account and logs in."""
    with st.form("signup_form", border=False):
        first_name = st.text_input("First name", key="signup_first_name")
        email = st.text_input("Email", key="signup_email")
        password = st.text_input(
            "Password", type="password", key="signup_password",
            help=f"At least {config.PASSWORD_MIN_LENGTH} characters",
        )
        submitted = st.form_submit_button("Create account", type="primary", width="stretch")
    if submitted:
        try:
            user = sign_up(first_name, email, password)
        except EduMindError as error:
            st.error(error.user_message)
            return
        session.login_user(user)
        st.rerun()
