from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import RequireAuth, get_db
from app.core.logging import get_logger
from app.schemas.itinerary import (
    ActivitySlot,
    DisruptionAlert,
    ItineraryDayResponse,
    ReplanRequest,
    ScheduleUpdate
)
from app.services.itinerary_service import ItineraryService

logger = get_logger(__name__)
router = APIRouter()


@router.get("/day/{day_id}", response_model=ItineraryDayResponse)
async def get_day(
    day_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Get specific day details"""
    service = ItineraryService(db)
    day = await service.get_day(day_id, user_id=UUID(current_user["id"]))
    
    if not day:
        raise HTTPException(status_code=404, detail="Day not found")
    
    return day


@router.put("/day/{day_id}/schedule")
async def update_schedule(
    day_id: UUID,
    update: ScheduleUpdate,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Update day's schedule (manual editing)"""
    service = ItineraryService(db)
    updated = await service.update_schedule(
        day_id=day_id,
        user_id=UUID(current_user["id"]),
        schedule=update.schedule
    )
    
    logger.info("Schedule updated", day_id=str(day_id))
    return updated


@router.post("/day/{day_id}/activities/{activity_id}")
async def add_activity(
    day_id: UUID,
    activity_id: UUID,
    slot: ActivitySlot,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Add activity to day"""
    service = ItineraryService(db)
    updated = await service.add_activity(
        day_id=day_id,
        activity_id=activity_id,
        slot=slot,
        user_id=UUID(current_user["id"])
    )
    
    return updated


@router.delete("/day/{day_id}/activities/{slot_id}")
async def remove_activity(
    day_id: UUID,
    slot_id: str,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Remove activity from day"""
    service = ItineraryService(db)
    updated = await service.remove_activity(
        day_id=day_id,
        slot_id=slot_id,
        user_id=UUID(current_user["id"])
    )
    
    return updated


@router.post("/{trip_id}/replan")
async def replan_itinerary(
    trip_id: UUID,
    request: ReplanRequest,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Request itinerary replanning"""
    from app.agents.replanning.agent import ReplanningAgent
    
    agent = ReplanningAgent(db)
    result = await agent.replan(
        trip_id=trip_id,
        user_id=UUID(current_user["id"]),
        request=request
    )
    
    return result


@router.post("/day/{day_id}/feedback")
async def submit_day_feedback(
    day_id: UUID,
    feedback: dict,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Submit feedback for day's activities"""
    service = ItineraryService(db)
    await service.record_feedback(
        day_id=day_id,
        user_id=UUID(current_user["id"]),
        feedback=feedback
    )
    
    return {"status": "feedback_recorded"}


@router.get("/{trip_id}/disruptions", response_model=List[DisruptionAlert])
async def get_disruptions(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Get current disruptions for trip"""
    service = ItineraryService(db)
    disruptions = await service.get_disruptions(
        trip_id=trip_id,
        user_id=UUID(current_user["id"])
    )
    
    return disruptions