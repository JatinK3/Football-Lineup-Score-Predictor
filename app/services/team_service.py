"""Business logic for team and team-player CRUD operations."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.team import Team
from app.models.team_player import TeamPlayer
from app.schemas.team import TeamCreate, TeamUpdate


async def create_team(db: AsyncSession, data: TeamCreate) -> Team:
    team = Team(
        user_id=data.user_id,
        team_name=data.team_name,
    )
    db.add(team)
    await db.flush()

    players = [
        TeamPlayer(
            team_id=team.id,
            player_name=p.player_name,
            position=p.position,
            jersey_number=p.jersey_number,
        )
        for p in data.players
    ]
    db.add_all(players)
    await db.commit()

    # Re-fetch with players eagerly loaded (flush/commit detaches the ORM state)
    result = await db.execute(
        select(Team)
        .options(selectinload(Team.players))
        .where(Team.id == team.id)
    )
    return result.scalar_one()


async def get_team_by_id(db: AsyncSession, team_id: uuid.UUID) -> Team | None:
    result = await db.execute(
        select(Team)
        .options(selectinload(Team.players))
        .where(Team.id == team_id)
    )
    return result.scalar_one_or_none()


async def get_teams_by_user(
    db: AsyncSession,
    user_id: uuid.UUID,
    skip: int = 0,
    limit: int = 20,
) -> list[Team]:
    result = await db.execute(
        select(Team)
        .options(selectinload(Team.players))
        .where(Team.user_id == user_id)
        .order_by(Team.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def update_team(
    db: AsyncSession, team: Team, data: TeamUpdate
) -> Team:
    update_fields = data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(team, field, value)
    await db.commit()
    await db.refresh(team)
    return team


async def set_team_score(
    db: AsyncSession, team: Team, score: float
) -> Team:
    team.team_score = score
    await db.commit()
    await db.refresh(team)
    return team


async def set_player_ratings(
    db: AsyncSession,
    team: Team,
    ratings: dict[str, float],
) -> Team:
    """Update ovr_rating for each player in the team.

    Args:
        ratings: mapping of player_name -> ovr_rating
    """
    for player in team.players:
        if player.player_name in ratings:
            player.ovr_rating = ratings[player.player_name]
    await db.commit()
    await db.refresh(team)
    return team


async def delete_team(db: AsyncSession, team: Team) -> None:
    await db.delete(team)
    await db.commit()


async def get_leaderboard(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 20,
) -> list[Team]:
    result = await db.execute(
        select(Team)
        .options(selectinload(Team.players))
        .where(Team.team_score.is_not(None))
        .order_by(Team.team_score.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())
