"""AI scoring evaluation endpoints."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.scoring import ScoringRequest, ScoringResponse
from app.services import scoring_service, team_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/evaluate", response_model=ScoringResponse)
async def evaluate_team(
    data: ScoringRequest,
    db: AsyncSession = Depends(get_db),
) -> ScoringResponse:
    team = await team_service.get_team_by_id(db, data.team_id)
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found",
        )

    if len(team.players) != 11:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Team must have exactly 11 players, found {len(team.players)}",
        )

    try:
        result = await scoring_service.score_team(team)
    except RuntimeError as exc:
        logger.error("Scoring failed for team %s: %s", data.team_id, exc)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI scoring service unavailable. Please try again.",
        ) from exc

    # Persist scores back to DB
    ratings = {ps.player_name: ps.ovr_rating for ps in result.player_scores}
    await team_service.set_player_ratings(db, team, ratings)
    await team_service.set_team_score(db, team, result.team_score)

    return result
