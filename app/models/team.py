import uuid
from datetime import datetime

from sqlalchemy import ForeignKey, String, Float, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    team_name: Mapped[str | None] = mapped_column(String(100))
    team_score: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="teams")  # noqa: F821
    players: Mapped[list["TeamPlayer"]] = relationship(  # noqa: F821
        back_populates="team", cascade="all, delete-orphan"
    )
