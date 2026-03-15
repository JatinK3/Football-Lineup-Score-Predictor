import uuid
from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator


# ── Shared enum ──
class Position(StrEnum):
    # Goalkeeper
    GK = "GK"
    # Defenders
    CB = "CB"
    LB = "LB"
    RB = "RB"
    LWB = "LWB"
    RWB = "RWB"
    FB = "FB"
    SW = "SW"
    # Midfielders
    CM = "CM"
    CDM = "CDM"
    CAM = "CAM"
    LCM = "LCM"
    RCM = "RCM"
    LM = "LM"
    RM = "RM"
    DM = "DM"
    AM = "AM"
    # Forwards
    ST = "ST"
    CF = "CF"
    LW = "LW"
    RW = "RW"
    LF = "LF"
    RF = "RF"
    SS = "SS"


# ═══════════════════════════════════════
#  TeamPlayer schemas
# ═══════════════════════════════════════

# ── Create ──
class TeamPlayerCreate(BaseModel):
    player_name: str = Field(
        min_length=1, max_length=100, examples=["Lionel Messi"]
    )
    position: Position = Field(examples=["FWD"])
    jersey_number: int = Field(ge=1, le=99, examples=[10])


# ── Update ──
class TeamPlayerUpdate(BaseModel):
    player_name: str | None = Field(default=None, min_length=1, max_length=100)
    position: Position | None = None
    jersey_number: int | None = Field(default=None, ge=1, le=99)


# ── Response ──
class TeamPlayerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    team_id: uuid.UUID
    player_name: str
    position: Position
    jersey_number: int
    ovr_rating: float | None = None


# ═══════════════════════════════════════
#  Team schemas
# ═══════════════════════════════════════

# ── Create ──
class TeamCreate(BaseModel):
    user_id: uuid.UUID
    team_name: str | None = Field(default=None, max_length=100, examples=["Dream XI"])
    players: list[TeamPlayerCreate] = Field(min_length=11, max_length=11)

    @model_validator(mode="after")
    def validate_unique_jersey_numbers(self) -> "TeamCreate":
        numbers = [p.jersey_number for p in self.players]
        if len(numbers) != len(set(numbers)):
            raise ValueError("Each player must have a unique jersey number")
        return self


# ── Update ──
class TeamUpdate(BaseModel):
    team_name: str | None = Field(default=None, max_length=100)


# ── Response (compact — no nested players) ──
class TeamResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    team_name: str | None
    team_score: float | None
    created_at: datetime


# ── Response (full — includes nested players) ──
class TeamDetailResponse(TeamResponse):
    players: list[TeamPlayerResponse] = []
