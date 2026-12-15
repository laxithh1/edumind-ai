"""The top navigation bar: logo, page links and the profile menu. It only displays and switches pages."""

from html import escape

import streamlit as st

from edumind.ui import session, style
from edumind.ui.auth_page import log_out

NAV_ITEMS = [
    ("home", "Notebooks", ":material/menu_book:"),
    ("help", "Help", ":material/help:"),
]


def render_topbar(user: dict) -> None:
    """Show the bar across the top of every page after login."""
    current = "home" if session.get_open_notebook() is not None else session.get_page()
    with st.container(horizontal=True, vertical_alignment="center", gap="small", key="topbar"):
        st.html(f'<div class="tb-brand">{style.logo_full_img()}</div>', width="content")
        for page, label, icon in NAV_ITEMS:
            state = "on" if page == current else "off"
            if st.button(label, icon=icon, type="tertiary", key=f"nav_{page}_{state}"):
                session.go_to(page)
                st.rerun()
        st.space("stretch")
        _render_profile_menu(user)


def _render_profile_menu(user: dict) -> None:
    """The profile button on the right; it opens Settings, Help and Log out."""
    initial = escape(user["first_name"][:1].upper() or "?")
    st.html(f'<span class="tb-avatar" aria-hidden="true">{initial}</span>', width="content")
    with st.popover(user["first_name"], key="profile_menu"):
        st.markdown(f"**{user['first_name']}**")
        st.caption(user["email"])
        st.divider()
        if st.button("Settings", icon=":material/settings:", type="tertiary", key="menu_settings"):
            session.go_to("settings")
            st.rerun()
        if st.button("Help & FAQ", icon=":material/help:", type="tertiary", key="menu_help"):
            session.go_to("help")
            st.rerun()
        if st.button("Log out", icon=":material/logout:", type="tertiary", key="menu_logout"):
            log_out()
            st.rerun()
