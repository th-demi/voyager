from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.logging import get_logger
from app.mcp.client import mcp_client
from app.services.base import BaseService

logger = get_logger(__name__)


class RealtimeService(BaseService):
    """Real-time data aggregation service"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
    
    async def get_status(self, trip_id: UUID, user_id: UUID) -> dict:
        """Get comprehensive trip status"""
        from app.services.trip_service import TripService
        
        trip_service = TripService(self.db)
        trip = await trip_service.get_trip(trip_id, user_id)
        
        if not trip:
            raise ValueError("Trip not found")
        
        # Aggregate all real-time data
        weather = await self.get_weather(trip_id, user_id)
        transit = await self.get_transit_status(trip_id, user_id)
        crowds = await self.get_crowd_levels(trip_id, user_id)
        
        return {
            "trip_id": str(trip_id),
            "status": trip.status.value,
            "current_day": self._get_current_day(trip),
            "weather": weather,
            "transit": transit,
            "crowd_levels": crowds,
            "active_disruptions": trip.active_disruptions,
            "last_updated": datetime.utcnow().isoformat()
        }
    
    async def update_location(
        self,
        trip_id: UUID,
        user_id: UUID,
        location: dict
    ) -> None:
        """Update user location"""
        from app.services.trip_service import TripService
        
        trip_service = TripService(self.db)
        trip = await trip_service.get_trip(trip_id, user_id)
        
        if not trip:
            return
        
        trip.current_location = {
            **location,
            "updated_at": datetime.utcnow().isoformat()
        }
        
        await self.commit()
        
        # Check for proximity alerts
        await self._check_proximity_alerts(trip, location)
    
    async def get_weather(self, trip_id: UUID, user_id: UUID) -> dict:
        """Get weather for trip location"""
        from app.services.trip_service import TripService
        
        trip_service = TripService(self.db)
        trip = await trip_service.get_trip(trip_id, user_id)
        
        if not trip or not trip.destination:
            return {}
        
        # Get from MCP
        try:
            weather = await mcp_client.get_weather_forecast(
                lat=trip.destination.latitude,
                lon=trip.destination.longitude,
                days=7
            )
            return weather
        except Exception as e:
            logger.error(f"Failed to get weather: {e}")
            return {}
    
    async def get_transit_status(self, trip_id: UUID, user_id: UUID) -> dict:
        """Get transit status for trip activities"""
        # Would query transit APIs for planned routes
        return {
            "status": "normal",
            "delays": [],
            "alternatives": []
        }
    
    async def get_crowd_levels(self, trip_id: UUID, user_id: UUID) -> List[dict]:
        """Get crowd levels for planned activities"""
        from app.services.trip_service import TripService
        
        trip_service = TripService(self.db)
        trip = await trip_service.get_trip(trip_id, user_id)
        
        if not trip:
            return []
        
        crowd_data = []
        for day in trip.days:
            for slot in day.schedule or []:
                if slot.get("activity_id"):
                    try:
                        # Get from Google Maps MCP
                        crowd = await mcp_client.get_place_crowdedness(
                            slot["activity_id"]
                        )
                        crowd_data.append({
                            "activity_id": slot["activity_id"],
                            "name": slot.get("name"),
                            "crowd_level": crowd.get("current_popularity"),
                            "usual_crowd": crowd.get("usual_popularity")
                        })
                    except Exception as e:
                        logger.debug(f"Failed to get crowd level: {e}")
        
        return crowd_data
    
    async def check_availability(
        self,
        trip_id: UUID,
        activity_ids: List[str],
        user_id: UUID
    ) -> List[dict]:
        """Check real-time availability"""
        availability = []
        
        for activity_id in activity_ids:
            try:
                # Check booking.com or other sources
                result = await mcp_client.check_availability(activity_id)
                availability.append({
                    "activity_id": activity_id,
                    "available": result.get("available"),
                    "price": result.get("price"),
                    "next_available": result.get("next_available")
                })
            except Exception as e:
                availability.append({
                    "activity_id": activity_id,
                    "available": None,
                    "error": str(e)
                })
        
        return availability
    
    async def _check_proximity_alerts(self, trip, location: dict) -> None:
        """Check if user is near any relevant points"""
        # Would implement geofencing logic
        pass
    
    def _get_current_day(self, trip) -> Optional[int]:
        """Determine which day of trip we're on"""
        from datetime import date
        
        today = date.today()
        
        if today < trip.start_date:
            return 0  # Trip hasn't started
        elif today > trip.end_date:
            return -1  # Trip ended
        
        return (today - trip.start_date).days + 1