import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ── Create ──
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50, examples=["ronaldo_fan99"])
    email: EmailStr = Field(max_length=100, examples=["user@example.com"])


# ── Update ──
class UserUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=50)
    email: EmailStr | None = Field(default=None, max_length=100)


# ── Response ──
class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    username: str
    email: str
    created_at: datetime
