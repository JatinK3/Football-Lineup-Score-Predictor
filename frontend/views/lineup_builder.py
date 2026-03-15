"""Lineup builder -- create a team of 11 players and get AI scores."""

import streamlit as st
import pandas as pd

from frontend.api_client import POSITIONS, create_team, evaluate_team


def _empty_player(idx: int) -> dict:
    return {"player_name": "", "position": POSITIONS[0], "jersey_number": idx + 1}


def render() -> None:
    st.header("Build Your Dream XI")

    user = st.session_state.get("user")
    if not user:
        st.info("Please register or login first.")
        return

    team_name = st.text_input("Team Name", value="My Dream XI", max_chars=100)

    st.subheader("Add 11 Players")

    # Initialize players in session state
    if "players" not in st.session_state:
        st.session_state["players"] = [_empty_player(i) for i in range(11)]

    players = st.session_state["players"]

    for i in range(11):
        with st.expander(f"Player {i + 1}", expanded=(i < 1)):
            cols = st.columns([3, 2, 1])
            with cols[0]:
                players[i]["player_name"] = st.text_input(
                    "Name", value=players[i]["player_name"], key=f"name_{i}", max_chars=100
                )
            with cols[1]:
                current_pos = players[i]["position"]
                pos_index = POSITIONS.index(current_pos) if current_pos in POSITIONS else 0
                players[i]["position"] = st.selectbox(
                    "Position", POSITIONS, index=pos_index, key=f"pos_{i}"
                )
            with cols[2]:
                players[i]["jersey_number"] = st.number_input(
                    "#", min_value=1, max_value=99,
                    value=players[i]["jersey_number"], key=f"jersey_{i}"
                )

    # ── Preview table ──
    st.subheader("Lineup Preview")
    preview_data = [
        {"#": p["jersey_number"], "Player": p["player_name"], "Pos": p["position"]}
        for p in players if p["player_name"]
    ]
    if preview_data:
        st.dataframe(pd.DataFrame(preview_data), use_container_width=True, hide_index=True)

    st.markdown(f"**Players filled:** {len([p for p in players if p['player_name']])} / 11")

    # ── Submit ──
    if st.button("Submit & Score Team", type="primary"):
        # Validate
        empty = [i + 1 for i, p in enumerate(players) if not p["player_name"]]
        if empty:
            st.error(f"Missing player name for slot(s): {', '.join(map(str, empty))}")
            return

        jerseys = [p["jersey_number"] for p in players]
        if len(jerseys) != len(set(jerseys)):
            st.error("Each player must have a unique jersey number.")
            return

        # Create team
        with st.spinner("Creating team..."):
            team = create_team(user["id"], team_name, players)
        if not team:
            return

        st.success(f"Team created! ID: `{team['id']}`")

        # Score team
        with st.spinner("AI is evaluating your lineup..."):
            scoring = evaluate_team(team["id"])
        if not scoring:
            return

        # Display results
        st.session_state["last_scoring"] = scoring
        _show_scores(scoring)


def _show_scores(scoring: dict) -> None:
    st.subheader("AI Scoring Results")
    st.metric("Team Overall Score", f"{scoring['team_score']:.1f} / 99")

    rows = [
        {
            "Player": ps["player_name"],
            "Position": ps["position"],
            "OVR Rating": ps["ovr_rating"],
        }
        for ps in scoring["player_scores"]
    ]
    df = pd.DataFrame(rows).sort_values("OVR Rating", ascending=False)
    st.dataframe(df, use_container_width=True, hide_index=True)
