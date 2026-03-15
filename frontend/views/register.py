"""User registration page."""

import streamlit as st

from frontend.api_client import register_user


def render() -> None:
    st.header("Register")

    with st.form("register_form"):
        username = st.text_input("Username", max_chars=50)
        email = st.text_input("Email")
        submitted = st.form_submit_button("Create Account")

    if submitted:
        if not username or not email:
            st.warning("Please fill in all fields.")
            return

        result = register_user(username, email)
        if result:
            st.success(f"Account created! Your User ID: `{result['id']}`")
            st.session_state["user"] = result
