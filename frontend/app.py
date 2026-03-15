"""Streamlit frontend entry point."""

import sys
from pathlib import Path

# Ensure the project root is on sys.path so "frontend.x" imports work
# regardless of whether Streamlit is launched from the project root or frontend/
_project_root = str(Path(__file__).resolve().parent.parent)
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

import streamlit as st

from frontend.views import register, login, lineup_builder, my_teams, leaderboard

st.set_page_config(
    page_title="Football Lineup Score Predictor",
    page_icon="⚽",
    layout="wide",
)

# ── Sidebar: user status + navigation ──
with st.sidebar:
    st.title("Football Lineup Predictor")

    user = st.session_state.get("user")
    if user:
        st.success(f"Logged in as **{user['username']}**")
        if st.button("Logout"):
            del st.session_state["user"]
            st.rerun()

    st.divider()

    page = st.radio(
        "Navigate",
        ["Build Lineup", "My Teams", "Leaderboard", "Register", "Login"],
        label_visibility="collapsed",
    )

# ── Page routing ──
match page:
    case "Register":
        register.render()
    case "Login":
        login.render()
    case "Build Lineup":
        lineup_builder.render()
    case "My Teams":
        my_teams.render()
    case "Leaderboard":
        leaderboard.render()
