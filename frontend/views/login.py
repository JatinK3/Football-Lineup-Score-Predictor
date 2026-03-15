"""User login page (lookup by email)."""

import streamlit as st

from frontend.api_client import login_user


def render() -> None:
    st.header("Login")

    with st.form("login_form"):
        email = st.text_input("Enter your email address")
        submitted = st.form_submit_button("Login")

    if submitted:
        if not email:
            st.warning("Please enter your email.")
            return

        result = login_user(email.strip())
        if result:
            st.session_state["user"] = result
            st.success(f"Welcome back, **{result['username']}**!")
