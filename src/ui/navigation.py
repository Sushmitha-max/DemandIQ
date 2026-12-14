import streamlit as st

from src.config.settings import DASHBOARD_PAGES


def render_navigation():
    """Render the existing five-page sidebar navigation."""

    st.sidebar.markdown("### Navigation")
    page = st.sidebar.radio(
        "Choose Dashboard",
        DASHBOARD_PAGES,
        label_visibility="collapsed",
    )
    st.sidebar.markdown("### Filters")
    return page
