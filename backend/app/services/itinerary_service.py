from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.trip import ItineraryDay, Trip
from app.schemas.itinerary import ActivitySlot, ReplanRequest
from app.services.base import BaseService

logger = get_logger(__name__)


class ItineraryService(BaseService[ItineraryDay]):
    """Itinerary business logic"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
    
    async def get_day(
        self,
        day_id: UUID,
        user_id: Optional[UUID] = None
    ) -> Optional[ItineraryDay]:
        """Get itinerary day"""
        result = await self.db.execute(
            select(ItineraryDay)
            .where(ItineraryDay.id == day_id)
            .options(selectinload(ItineraryDay.trip))
        )
        day = result.scalar_one_or_none()
        
        if day and user_id and day.trip.user_id != user_id:
            return None
        
        return day
    
    async def update_schedule(
        self,
        day_id: UUID,
        user_id: UUID,
        schedule: List[ActivitySlot]
    ) -> ItineraryDay:
        """Update day's schedule"""
        day = await self.get_day(day_id, user_id)
        if not day:
            raise ValueError("Day not found")
        
        # Convert slots to dicts
        day.schedule = [slot.model_dump() for slot in schedule]
        
        # Recalculate metrics
        day.total_cost = sum(slot.cost for slot in schedule if slot.type == "activity")
        
        await self.commit()
        await self.refresh(day)
        
        return day
    
    async def add_activity(
        self,
        day_id: UUID,
        activity_id: UUID,
        slot: ActivitySlot,
        user_id: UUID
    ) -> ItineraryDay:
        """Add activity to day"""
        day = await self.get_day(day_id, user_id)
        if not day:
            raise ValueError("Day not found")
        
        # Add to schedule
        schedule = day.schedule or []
        schedule.append(slot.model_dump())
        
        # Sort by start time
        schedule.sort(key=lambda x: x["start_time"])
        
        day.schedule = schedule
        await self.commit()
        await self.refresh(day)
        
        return day
    
    async def remove_activity(
        self,
        day_id: UUID,
        slot_id: str,
        user_id: UUID
    ) -> ItineraryDay:
        """Remove activity from day"""
        day = await self.get_day(day_id, user_id)
        if not day:
            raise ValueError("Day not found")
        
        day.schedule = [s for s in day.schedule if s.get("id") != slot_id]
        
        await self.commit()
        await self.refresh(day)
        
        return day
    
    async def record_feedback(
        self,
        day_id: UUID,
        user_id: UUID,
        feedback: dict
    ) -> None:
        """Record user feedback for day's activities"""
        # Update user behavior profile
        from app.services.user_service import UserService
        
        user_service = UserService(self.db)
        await user_service.update_behavior_profile(
            user_id,
            {
                "day_id": str(day_id),
                "feedback": feedback,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
        
        logger.info(f"Feedback recorded for day {day_id}")
    
    async def get_disruptions(
        self,
        trip_id: UUID,
        user_id: UUID
    ) -> List[dict]:
        """Get current disruptions for trip"""
        trip_result = await self.db.execute(
            select(Trip).where(Trip.id == trip_id, Trip.user_id == user_id)
        )
        trip = trip_result.scalar_one_or_none()
        
        if not trip:
            return []
        
        return trip.active_disruptions or []
    
    async def add_disruption(
        self,
        trip_id: UUID,
        disruption: dict
    ) -> None:
        """Add disruption to trip"""
        trip = await self.db.get(Trip, trip_id)
        if not trip:
            return
        
        disruptions = trip.active_disruptions or []
        disruptions.append({
            **disruption,
            "detected_at": datetime.utcnow().isoformat()
        })
        
        trip.active_disruptions = disruptions
        await self.commit()