"""Global leaderboard endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.team import TeamDetailResponse
from app.services import team_service

router = APIRouter()


@router.get("/", response_model=list[TeamDetailResponse])
async def get_leaderboard(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> list[TeamDetailResponse]:
    teams = await team_service.get_leaderboard(db, skip, limit)
    return [TeamDetailResponse.model_validate(t) for t in teams]
