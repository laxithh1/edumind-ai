"""The landing page with login and sign-up. It only displays; the rules live in edumind/auth/service.py."""

import streamlit as st

from edumind import config
from edumind.auth.service import log_in, sign_up
from edumind.errors import EduMindError
from edumind.ui import landing, session, style


def render_auth_page() -> None:
    """Show the promise and the forms next to a live product screen, then the details below."""
    style.apply_landing_theme()
    intro, screen = st.columns([1, 1.12], gap="large")
    with intro:
        landing.render_intro()
        with st.container(border=True, key="auth_card"):
            login_tab, signup_tab = st.tabs(["Log in", "Sign up"])
            with login_tab:
                _render_login_form()
            with signup_tab:
                _render_signup_form()
    with screen:
        landing.render_product_screen()
    landing.render_sections()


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
