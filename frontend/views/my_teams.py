"""View and manage the logged-in user's teams."""

import streamlit as st
import pandas as pd

from frontend.api_client import get_user_teams, get_team, delete_team


def render() -> None:
    st.header("My Teams")

    user = st.session_state.get("user")
    if not user:
        st.info("Please register or login first.")
        return

    teams = get_user_teams(user["id"])
    if teams is None:
        return
    if not teams:
        st.info("You haven't created any teams yet. Head to **Build Lineup** to get started!")
        return

    for team in teams:
        score_label = f"Score: {team['team_score']:.1f}" if team["team_score"] else "Not scored"
        with st.expander(f"{team['team_name'] or 'Unnamed Team'} -- {score_label}"):
            st.caption(f"Team ID: `{team['id']}`  |  Created: {team['created_at']}")

            # Fetch full detail with players
            detail = get_team(team["id"])
            if detail and detail.get("players"):
                rows = [
                    {
                        "#": p["jersey_number"],
                        "Player": p["player_name"],
                        "Pos": p["position"],
                        "OVR": p["ovr_rating"] if p["ovr_rating"] else "-",
                    }
                    for p in detail["players"]
                ]
                st.dataframe(
                    pd.DataFrame(rows), use_container_width=True, hide_index=True
                )

            if st.button("Delete", key=f"del_{team['id']}"):
                if delete_team(team["id"]):
                    st.success("Team deleted.")
                    st.rerun()
