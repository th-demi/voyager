from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import RequireAuth, get_db
from app.core.logging import get_logger
from app.services.realtime_service import RealtimeService

logger = get_logger(__name__)
router = APIRouter()


@router.get("/trip/{trip_id}/status")
async def get_trip_status(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Get real-time status of active trip"""
    rt_service = RealtimeService(db)
    status = await rt_service.get_status(
        trip_id=trip_id,
        user_id=UUID(current_user["id"])
    )
    
    return status


@router.post("/trip/{trip_id}/location")
async def update_location(
    trip_id: UUID,
    location: dict,  # {lat, lng, accuracy, timestamp}
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Update user location (called by mobile app)"""
    rt_service = RealtimeService(db)
    await rt_service.update_location(
        trip_id=trip_id,
        user_id=UUID(current_user["id"]),
        location=location
    )
    
    # Check for nearby recommendations or alerts
    nearby = await rt_service.get_nearby_recommendations(
        trip_id=trip_id,
        location=location
    )
    
    return {"nearby": nearby}


@router.get("/trip/{trip_id}/weather")
async def get_weather_updates(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Get current and forecasted weather for trip"""
    rt_service = RealtimeService(db)
    weather = await rt_service.get_weather(trip_id, UUID(current_user["id"]))
    return weather


@router.get("/trip/{trip_id}/transit")
async def get_transit_updates(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Get real-time transit information"""
    rt_service = RealtimeService(db)
    transit = await rt_service.get_transit_status(trip_id, UUID(current_user["id"]))
    return transit


@router.get("/trip/{trip_id}/crowds")
async def get_crowd_levels(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Get real-time crowd levels for planned activities"""
    rt_service = RealtimeService(db)
    crowds = await rt_service.get_crowd_levels(trip_id, UUID(current_user["id"]))
    return crowds


@router.post("/trip/{trip_id}/check-availability")
async def check_realtime_availability(
    trip_id: UUID,
    activity_ids: list,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Check real-time availability for activities"""
    rt_service = RealtimeService(db)
    availability = await rt_service.check_availability(
        trip_id=trip_id,
        activity_ids=activity_ids,
        user_id=UUID(current_user["id"])
    )
    
    return availability