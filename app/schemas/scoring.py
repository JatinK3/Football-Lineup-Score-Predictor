"""Pydantic schemas for AI scoring request/response validation."""

import uuid

from pydantic import BaseModel, ConfigDict, Field


# ── Request: team to be scored ──
class ScoringRequest(BaseModel):
    team_id: uuid.UUID


# ── Individual player result from AI ──
class PlayerScore(BaseModel):
    player_name: str = Field(min_length=1)
    position: str = Field(min_length=1)
    ovr_rating: float = Field(ge=0, le=99)


# ── Full scoring response ──
class ScoringResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    team_id: uuid.UUID
    team_score: float = Field(ge=0, le=99)
    player_scores: list[PlayerScore]
