"""Settings: profile, password and account. It only displays; the rules live in edumind/auth/service.py."""

import streamlit as st

from edumind import config
from edumind.auth.service import change_first_name, change_password, delete_account
from edumind.errors import EduMindError
from edumind.ui import session


def render_settings_page(user: dict) -> None:
    """Show the settings tabs."""
    with st.container(key="page_intro"):
        st.title("Settings")
        st.caption("Manage your profile, password and account.")
    profile_tab, password_tab, study_tab, account_tab = st.tabs(
        [":material/person: Profile", ":material/lock: Password", ":material/auto_awesome: AI & study", ":material/manage_accounts: Account"]
    )
    with profile_tab:
        _render_profile(user)
    with password_tab:
        _render_password(user)
    with study_tab:
        _render_study_info()
    with account_tab:
        _render_delete_account(user)


def _render_profile(user: dict) -> None:
    """Change the first name; the email is shown but can't be changed."""
    with st.form("profile_form", border=False, width=520):
        first_name = st.text_input("First name", value=user["first_name"], key="settings_first_name")
        st.text_input("Email", value=user["email"], disabled=True, help="Your email is your login and can't be changed.")
        saved = st.form_submit_button("Save changes", type="primary")
    if saved:
        try:
            session.login_user(change_first_name(user, first_name))
        except EduMindError as error:
            st.error(error.user_message)
            return
        st.toast("Profile saved", icon=":material/check:")
        st.rerun()


def _render_password(user: dict) -> None:
    """Change the password after checking the current one."""
    with st.form("password_form", border=False, clear_on_submit=True, width=520):
        current = st.text_input("Current password", type="password", key="settings_current_password")
        new = st.text_input(
            "New password", type="password", key="settings_new_password",
            help=f"At least {config.PASSWORD_MIN_LENGTH} characters",
        )
        confirm = st.text_input("Repeat new password", type="password", key="settings_confirm_password")
        saved = st.form_submit_button("Change password", type="primary")
    if saved:
        try:
            change_password(user, current, new, confirm)
        except EduMindError as error:
            st.error(error.user_message)
            return
        st.success("Password changed.")


def _render_study_info() -> None:
    """How the AI works for this student, in plain words."""
    st.markdown("**AI model**")
    st.caption(f"Answers are written by `{config.llm_model()}`, using only passages found in your PDFs.")
    st.markdown("**How answers are checked**")
    st.caption(
        "Every answer lists the file and page it came from. If your files don't cover a question, "
        "EduMind says so before it offers any general knowledge."
    )


def _render_delete_account(user: dict) -> None:
    """Delete the account after the student confirms with their password."""
    st.markdown("**Delete account**")
    st.caption("This removes your account and every notebook, PDF, chat, summary and quiz in it. It can't be undone.")
    with st.form("delete_account_form", border=False, width=520):
        password = st.text_input("Password", type="password", key="settings_delete_password")
        sure = st.checkbox("I understand this can't be undone", key="settings_delete_sure")
        submitted = st.form_submit_button("Delete my account", icon=":material/delete_forever:")
    if submitted:
        if not sure:
            st.error("Tick the box to confirm first.")
            return
        try:
            delete_account(user, password)
        except EduMindError as error:
            st.error(error.user_message)
            return
        session.logout()
        st.rerun()
