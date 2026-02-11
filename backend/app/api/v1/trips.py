from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import CommonDeps, RequireAuth, get_db
from app.core.logging import get_logger
from app.schemas.common import PaginatedResponse
from app.schemas.itinerary import ItineraryDayResponse
from app.schemas.trip import TripConstraints, TripCreate, TripResponse, TripUpdate
from app.services.trip_service import TripService

logger = get_logger(__name__)
router = APIRouter()


@router.post("", response_model=TripResponse, status_code=status.HTTP_201_CREATED)
async def create_trip(
    trip_data: TripCreate,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Create a new trip with initial itinerary generation"""
    trip_service = TripService(db)
    
    # Create trip
    trip = await trip_service.create_trip(
        user_id=UUID(current_user["id"]),
        trip_data=trip_data
    )
    
    # Trigger async itinerary generation
    await trip_service.generate_initial_itinerary(trip.id)
    
    logger.info("Trip created", trip_id=str(trip.id), user_id=current_user["id"])
    return trip


@router.get("", response_model=PaginatedResponse[TripResponse])
async def list_trips(
    status: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """List user's trips with pagination"""
    trip_service = TripService(db)
    trips, total = await trip_service.list_trips(
        user_id=UUID(current_user["id"]),
        status=status,
        page=page,
        page_size=page_size
    )
    
    return PaginatedResponse.create(
        items=trips,
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/{trip_id}", response_model=TripResponse)
async def get_trip(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Get trip details"""
    trip_service = TripService(db)
    trip = await trip_service.get_trip(trip_id, user_id=UUID(current_user["id"]))
    
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    
    return trip


@router.put("/{trip_id}", response_model=TripResponse)
async def update_trip(
    trip_id: UUID,
    update_data: TripUpdate,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Update trip details"""
    trip_service = TripService(db)
    trip = await trip_service.update_trip(
        trip_id=trip_id,
        user_id=UUID(current_user["id"]),
        update_data=update_data
    )
    
    logger.info("Trip updated", trip_id=str(trip_id))
    return trip


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_trip(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Delete a trip"""
    trip_service = TripService(db)
    await trip_service.delete_trip(trip_id, user_id=UUID(current_user["id"]))
    
    logger.info("Trip deleted", trip_id=str(trip_id))
    return None


@router.post("/{trip_id}/clone", response_model=TripResponse)
async def clone_trip(
    trip_id: UUID,
    new_dates: dict,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Clone an existing trip with new dates"""
    trip_service = TripService(db)
    new_trip = await trip_service.clone_trip(
        trip_id=trip_id,
        user_id=UUID(current_user["id"]),
        new_dates=new_dates
    )
    
    logger.info("Trip cloned", original_id=str(trip_id), new_id=str(new_trip.id))
    return new_trip


@router.get("/{trip_id}/itinerary", response_model=List[ItineraryDayResponse])
async def get_itinerary(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Get full itinerary for a trip"""
    trip_service = TripService(db)
    itinerary = await trip_service.get_itinerary(
        trip_id=trip_id,
        user_id=UUID(current_user["id"])
    )
    return itinerary


@router.post("/{trip_id}/optimize")
async def optimize_trip(
    trip_id: UUID,
    objectives: List[str] = Query(default=["experience", "cost", "time"]),
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Run multi-objective optimization on trip"""
    from app.services.optimization_service import OptimizationService
    
    opt_service = OptimizationService(db)
    solutions = await opt_service.optimize_trip(
        trip_id=trip_id,
        user_id=UUID(current_user["id"]),
        objectives=objectives
    )
    
    return {
        "solutions": solutions,
        "recommended": solutions[0] if solutions else None
    }


@router.post("/{trip_id}/start")
async def start_trip(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Mark trip as active (start real-time tracking)"""
    trip_service = TripService(db)
    trip = await trip_service.start_trip(
        trip_id=trip_id,
        user_id=UUID(current_user["id"])
    )
    
    logger.info("Trip started", trip_id=str(trip_id))
    return trip


@router.post("/{trip_id}/complete")
async def complete_trip(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Mark trip as completed"""
    trip_service = TripService(db)
    trip = await trip_service.complete_trip(
        trip_id=trip_id,
        user_id=UUID(current_user["id"])
    )
    
    logger.info("Trip completed", trip_id=str(trip_id))
    return trip