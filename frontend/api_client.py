"""HTTP client for the FastAPI backend."""

import requests
import streamlit as st

API_BASE = "http://localhost:9001/api/v1"

# ── Positions available in the backend ──
POSITIONS = [
    "GK",
    "CB", "LB", "RB", "LWB", "RWB", "FB", "SW",
    "CM", "CDM", "CAM", "LCM", "RCM", "LM", "RM", "DM", "AM",
    "ST", "CF", "LW", "RW", "LF", "RF", "SS",
]


def _handle_response(resp: requests.Response) -> dict | list | None:
    """Return JSON on success, show error on failure."""
    if resp.status_code in (200, 201):
        return resp.json()
    if resp.status_code == 204:
        return None

    try:
        detail = resp.json().get("detail", resp.text)
    except Exception:
        detail = resp.text
    st.error(f"API error ({resp.status_code}): {detail}")
    return None


# ═══════════════════════════════════
#  Users
# ═══════════════════════════════════

def register_user(username: str, email: str) -> dict | None:
    resp = requests.post(
        f"{API_BASE}/users/",
        json={"username": username, "email": email},
    )
    return _handle_response(resp)


def get_user(user_id: str) -> dict | None:
    resp = requests.get(f"{API_BASE}/users/{user_id}")
    return _handle_response(resp)


def login_user(email: str) -> dict | None:
    resp = requests.get(f"{API_BASE}/users/login", params={"email": email})
    return _handle_response(resp)


# ═══════════════════════════════════
#  Teams
# ═══════════════════════════════════

def create_team(
    user_id: str,
    team_name: str,
    players: list[dict],
) -> dict | None:
    resp = requests.post(
        f"{API_BASE}/teams/",
        json={
            "user_id": user_id,
            "team_name": team_name,
            "players": players,
        },
    )
    return _handle_response(resp)


def get_team(team_id: str) -> dict | None:
    resp = requests.get(f"{API_BASE}/teams/{team_id}")
    return _handle_response(resp)


def get_user_teams(user_id: str) -> list | None:
    resp = requests.get(f"{API_BASE}/teams/user/{user_id}")
    return _handle_response(resp)


def delete_team(team_id: str) -> bool:
    resp = requests.delete(f"{API_BASE}/teams/{team_id}")
    _handle_response(resp)
    return resp.status_code == 204


# ═══════════════════════════════════
#  Scoring
# ═══════════════════════════════════

def evaluate_team(team_id: str) -> dict | None:
    resp = requests.post(
        f"{API_BASE}/scoring/evaluate",
        json={"team_id": team_id},
    )
    return _handle_response(resp)


# ═══════════════════════════════════
#  Leaderboard
# ═══════════════════════════════════

def get_leaderboard(skip: int = 0, limit: int = 20) -> list | None:
    resp = requests.get(
        f"{API_BASE}/leaderboard/",
        params={"skip": skip, "limit": limit},
    )
    return _handle_response(resp)
