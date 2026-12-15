"""The look of the app: logo files, the design system's CSS, and small decorative pieces."""

import base64
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).parent / "assets"
LOGO_MARK_SVG = ASSETS / "logo_mark.svg"
LOGO_FULL_SVG = ASSETS / "logo_full.svg"
FAVICON = ASSETS / "logo_mark.png"
COVER_COUNT = 4


def _css(file_name: str) -> str:
    """One stylesheet from the assets folder, ready for st.html."""
    return f"<style>{(ASSETS / file_name).read_text(encoding='utf-8')}</style>"


def apply_theme() -> None:
    """Load the design system. Call once, at the top of every run."""
    st.html(_css("theme.css"))


def apply_landing_theme() -> None:
    """Load the extra styles of the landing and login screen."""
    st.html(_css("landing.css"))


def logo_mark_img() -> str:
    """The logo mark as an <img> tag. st.html removes inline SVG, so the file is embedded as data."""
    data = base64.b64encode(LOGO_MARK_SVG.read_bytes()).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{data}" alt="" width="40" height="40">'


def logo_full_img(height: int = 34) -> str:
    """The full logo (mark and name) as an <img> tag for the top bar."""
    data = base64.b64encode(LOGO_FULL_SVG.read_bytes()).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{data}" alt="EduMind AI" height="{height}">'


def render_app_logo() -> None:
    """The logo above the sidebar, and just the mark when the sidebar is closed."""
    st.logo(str(LOGO_FULL_SVG), icon_image=str(LOGO_MARK_SVG), size="large")


def render_home_hero_art() -> None:
    """The small highlighted page on the home banner."""
    st.html('<div class="home-hero-lines" aria-hidden="true"><i></i><i></i><i></i><i></i></div>')


def render_notebook_cover(position: int) -> None:
    """A colored notebook cover with a highlighted page on it. The color cycles by position."""
    st.html(
        f'<div class="nb-cover c{position % COVER_COUNT}" aria-hidden="true">'
        '<div class="nb-page"><i></i><i></i><i></i><i></i></div></div>'
    )
