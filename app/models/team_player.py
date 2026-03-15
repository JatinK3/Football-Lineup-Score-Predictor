import uuid

from sqlalchemy import ForeignKey, String, Integer, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class TeamPlayer(Base):
    __tablename__ = "team_players"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    team_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("teams.id", ondelete="CASCADE"), nullable=False
    )
    player_name: Mapped[str] = mapped_column(String(100), nullable=False)
    position: Mapped[str] = mapped_column(String(20), nullable=False)
    jersey_number: Mapped[int] = mapped_column(Integer, nullable=False)
    ovr_rating: Mapped[float | None] = mapped_column(Float)

    team: Mapped["Team"] = relationship(back_populates="players")  # noqa: F821
