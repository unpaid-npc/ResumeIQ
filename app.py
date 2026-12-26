"""ResumeIQ - Streamlit entry point.

Run with:  streamlit run app.py
"""

import streamlit as st

from ui.components import inject_motion
from ui.pages import PAGES
from ui.styles import inject_styles

# set_page_config must be the first Streamlit call.
st.set_page_config(
    page_title="ResumeIQ",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="collapsed",
)
inject_styles()

if "active_page" not in st.session_state or st.session_state["active_page"] not in PAGES:
    st.session_state["active_page"] = "Overview"

active_page = st.session_state["active_page"]

# Persistent editorial top horizontal navigation bar (no sidebar).
with st.container(key="riq_navbar"):
    col_brand, col_links, col_cta = st.columns(
        [1.2, 2.2, 1.2], vertical_alignment="center"
    )
    with col_brand:
        st.markdown(
            '<div class="riq-nav-brand"><span class="riq-nav-mark"></span>ResumeIQ</div>',
            unsafe_allow_html=True,
        )
    with col_links:
        with st.container(
            horizontal=True,
            horizontal_alignment="center",
            vertical_alignment="center",
            gap="large",
        ):
            ov_key = (
                "navlink_overview_active"
                if active_page == "Overview"
                else "navlink_overview_idle"
            )
            if st.button("Overview", key=ov_key):
                st.session_state["active_page"] = "Overview"
                st.rerun()
            an_key = (
                "navlink_analyze_active"
                if active_page == "Analyze Resume"
                else "navlink_analyze_idle"
            )
            if st.button("Analyze Resume", key=an_key):
                st.session_state["active_page"] = "Analyze Resume"
                st.rerun()
    with col_cta:
        with st.container(
            horizontal=True,
            horizontal_alignment="right",
            vertical_alignment="center",
            key="nav_cta",
        ):
            cta_label = (
                "View Report" if st.session_state.get("report") is not None else "New Review"
            )
            if st.button(cta_label, key="nav_cta_btn"):
                st.session_state["active_page"] = "Analyze Resume"
                st.rerun()

PAGES[st.session_state["active_page"]]()
inject_motion()
