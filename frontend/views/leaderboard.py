"""Global leaderboard page."""

import streamlit as st
import pandas as pd

from frontend.api_client import get_leaderboard


def render() -> None:
    st.header("Leaderboard")

    teams = get_leaderboard(limit=50)
    if teams is None:
        return
    if not teams:
        st.info("No scored teams yet. Be the first to submit a lineup!")
        return

    rows = []
    for rank, team in enumerate(teams, start=1):
        rows.append({
            "Rank": rank,
            "Team": team["team_name"] or "Unnamed",
            "Score": round(team["team_score"], 1),
            "Players": ", ".join(
                p["player_name"] for p in team.get("players", [])
            ),
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
