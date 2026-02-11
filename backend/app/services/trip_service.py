from datetime import datetime, timedelta
from typing import List, Optional, Tuple
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.destination import Destination
from app.models.trip import ItineraryDay, Trip
from app.models.enums import TripStatus
from app.schemas.trip import TripCreate, TripUpdate
from app.services.base import BaseService

logger = get_logger(__name__)


class TripService(BaseService[Trip]):
    """Trip business logic"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
    
    async def create_trip(self, user_id: UUID, trip_data: TripCreate) -> Trip:
        """Create new trip"""
        # Get or create destination
        destination_id = trip_data.destination_id
        
        if not destination_id and trip_data.destination_name:
            # Try to find destination by name
            result = await self.db.execute(
                select(Destination).where(
                    Destination.name.ilike(f"%{trip_data.destination_name}%")
                )
            )
            dest = result.scalar_one_or_none()
            
            if dest:
                destination_id = dest.id
            else:
                # Create placeholder destination
                dest = Destination(
                    name=trip_data.destination_name,
                    country="Unknown",
                    latitude=0,
                    longitude=0
                )
                self.db.add(dest)
                await self.flush()
                destination_id = dest.id
        
        # Create trip
        trip = Trip(
            user_id=user_id,
            destination_id=destination_id,
            title=trip_data.title,
            description=trip_data.description,
            start_date=trip_data.start_date,
            end_date=trip_data.end_date,
            timezone=trip_data.timezone,
            constraints=trip_data.constraints.model_dump(),
            optimization_weights=trip_data.optimization_weights.model_dump()
        )
        
        self.db.add(trip)
        await self.flush()
        
        # Create day structure
        num_days = (trip_data.end_date - trip_data.start_date).days + 1
        
        for day_num in range(1, num_days + 1):
            current_date = trip_data.start_date + timedelta(days=day_num - 1)
            
            # Adjust energy target (slight fatigue over trip)
            energy = max(60, 100 - (day_num - 1) * 5)
            
            day = ItineraryDay(
                trip_id=trip.id,
                day_number=day_num,
                date=current_date,
                energy_target=energy
            )
            self.db.add(day)
        
        await self.commit()
        await self.refresh(trip)
        
        return trip
    
    async def get_trip(
        self,
        trip_id: UUID,
        user_id: Optional[UUID] = None
    ) -> Optional[Trip]:
        """Get trip by ID, optionally verifying user ownership"""
        result = await self.db.execute(
            select(Trip)
            .where(Trip.id == trip_id)
            .options(
                selectinload(Trip.days),
                selectinload(Trip.destination)
            )
        )
        trip = result.scalar_one_or_none()
        
        if trip and user_id and trip.user_id != user_id:
            return None
        
        return trip
    
    async def list_trips(
        self,
        user_id: UUID,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[List[Trip], int]:
        """List user's trips with pagination"""
        query = select(Trip).where(Trip.user_id == user_id)
        
        if status:
            query = query.where(Trip.status == status)
        
        # Get total count
        count_result = await self.db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar()
        
        # Get paginated results
        query = query.order_by(Trip.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)
        
        result = await self.db.execute(query)
        trips = result.scalars().all()
        
        return list(trips), total
    
    async def update_trip(
        self,
        trip_id: UUID,
        user_id: UUID,
        update_data: TripUpdate
    ) -> Trip:
        """Update trip"""
        trip = await self.get_trip(trip_id, user_id)
        if not trip:
            raise ValueError("Trip not found")
        
        update_dict = update_data.model_dump(exclude_unset=True)
        
        for field, value in update_dict.items():
            if field == "constraints" and value:
                trip.constraints.update(value)
            elif field == "optimization_weights" and value:
                trip.optimization_weights = value.model_dump()
            else:
                setattr(trip, field, value)
        
        trip.updated_at = datetime.utcnow()
        await self.commit()
        await self.refresh(trip)
        
        return trip
    
    async def delete_trip(self, trip_id: UUID, user_id: UUID) -> None:
        """Delete trip"""
        trip = await self.get_trip(trip_id, user_id)
        if not trip:
            raise ValueError("Trip not found")
        
        await self.db.delete(trip)
        await self.commit()
    
    async def clone_trip(
        self,
        trip_id: UUID,
        user_id: UUID,
        new_dates: dict
    ) -> Trip:
        """Clone existing trip with new dates"""
        from datetime import datetime
        
        original = await self.get_trip(trip_id, user_id)
        if not original:
            raise ValueError("Trip not found")
        
        # Parse new dates
        new_start = datetime.fromisoformat(new_dates["start_date"]).date()
        new_end = datetime.fromisoformat(new_dates["end_date"]).date()
        
        # Create new trip
        new_trip = Trip(
            user_id=user_id,
            destination_id=original.destination_id,
            title=f"{original.title} (Copy)",
            description=original.description,
            start_date=new_start,
            end_date=new_end,
            timezone=original.timezone,
            constraints=original.constraints.copy(),
            optimization_weights=original.optimization_weights.copy(),
            status=TripStatus.PLANNING
        )
        
        self.db.add(new_trip)
        await self.flush()
        
        # Clone days structure (without specific activities)
        date_offset = (new_start - original.start_date).days
        
        for original_day in original.days:
            new_date = original_day.date + timedelta(days=date_offset)
            
            new_day = ItineraryDay(
                trip_id=new_trip.id,
                day_number=original_day.day_number,
                date=new_date,
                energy_target=original_day.energy_target,
                meal_times=original_day.meal_times.copy(),
                start_time=original_day.start_time,
                end_time=original_day.end_time
            )
            self.db.add(new_day)
        
        await self.commit()
        await self.refresh(new_trip)
        
        return new_trip
    
    async def generate_initial_itinerary(self, trip_id: UUID) -> None:
        """Trigger initial itinerary generation (async)"""
        # In production, this would queue a background job
        logger.info(f"Starting itinerary generation for trip {trip_id}")
        
        # For now, we'll do it synchronously
        trip = await self.get_trip(trip_id)
        if not trip:
            return
        
        # Fetch activities for destination
        from app.services.rag_service import rag_service
        
        activities = await rag_service.get_activities_for_destination(
            trip.destination_id
        )
        
        # Run optimization
        from app.services.optimization_service import OptimizationService
        opt_service = OptimizationService(self.db)
        
        await opt_service.generate_initial_schedule(trip, activities)
        
        logger.info(f"Initial itinerary generated for trip {trip_id}")
    
    async def start_trip(self, trip_id: UUID, user_id: UUID) -> Trip:
        """Mark trip as active"""
        trip = await self.get_trip(trip_id, user_id)
        if not trip:
            raise ValueError("Trip not found")
        
        trip.status = TripStatus.ACTIVE
        await self.commit()
        await self.refresh(trip)
        
        return trip
    
    async def complete_trip(self, trip_id: UUID, user_id: UUID) -> Trip:
        """Mark trip as completed"""
        trip = await self.get_trip(trip_id, user_id)
        if not trip:
            raise ValueError("Trip not found")
        
        trip.status = TripStatus.COMPLETED
        await self.commit()
        await self.refresh(trip)
        
        return trip
    
    async def get_itinerary(self, trip_id: UUID, user_id: UUID) -> List[ItineraryDay]:
        """Get full itinerary"""
        trip = await self.get_trip(trip_id, user_id)
        if not trip:
            raise ValueError("Trip not found")
        
        return trip.days