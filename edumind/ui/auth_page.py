"""Login and sign-up screen. It only displays; the rules live in edumind/auth/service.py."""

import streamlit as st

from edumind import config
from edumind.auth.service import log_in, sign_up
from edumind.errors import EduMindError
from edumind.ui import session


def render_auth_page() -> None:
    """Show the centered login and sign-up tabs."""
    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        st.title(config.APP_NAME)
        st.caption("Study from your own course files.")
        login_tab, signup_tab = st.tabs(["Log in", "Sign up"])
        with login_tab:
            _render_login_form()
        with signup_tab:
            _render_signup_form()


def _render_login_form() -> None:
    """Email and password form that logs an existing student in."""
    with st.form("login_form"):
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        submitted = st.form_submit_button("Log in")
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
    with st.form("signup_form"):
        first_name = st.text_input("First name", key="signup_first_name")
        email = st.text_input("Email", key="signup_email")
        password = st.text_input(
            "Password", type="password", key="signup_password",
            help=f"At least {config.PASSWORD_MIN_LENGTH} characters",
        )
        submitted = st.form_submit_button("Create account")
    if submitted:
        try:
            user = sign_up(first_name, email, password)
        except EduMindError as error:
            st.error(error.user_message)
            return
        session.login_user(user)
        st.rerun()
