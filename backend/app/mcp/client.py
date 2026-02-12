import json
from typing import Any, Dict, Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential
from typing import Tuple

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class MCPClientManager:
    """Manager for Model Context Protocol clients"""
    
    def __init__(self):
        self.clients: Dict[str, Any] = {}
        self.httpx_client = httpx.AsyncClient(timeout=30.0)
    
    async def initialize(self):
        """Initialize all MCP connections"""
        # Google Maps
        if settings.GOOGLE_MAPS_API_KEY:
            self.clients["google_maps"] = GoogleMapsClient(
                api_key=settings.GOOGLE_MAPS_API_KEY,
                http_client=self.httpx_client
            )
        
        # Weather
        if settings.OPENWEATHER_API_KEY:
            self.clients["weather"] = WeatherClient(
                api_key=settings.OPENWEATHER_API_KEY,
                http_client=self.httpx_client
            )
        
        # Booking.com (placeholder)
        if settings.BOOKING_API_KEY:
            self.clients["booking"] = BookingClient(
                api_key=settings.BOOKING_API_KEY
            )
        
        logger.info(f"Initialized {len(self.clients)} MCP clients")
    
    async def close(self):
        """Close all connections"""
        await self.httpx_client.aclose()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def get_directions(
        self,
        origin: Tuple[float, float],
        destination: Tuple[float, float],
        mode: str = "walking"
    ) -> Dict:
        """Get directions from Google Maps"""
        client = self.clients.get("google_maps")
        if not client:
            raise Exception("Google Maps client not available")
        
        return await client.get_directions(origin, destination, mode)
    
    async def get_weather_forecast(
        self,
        lat: float,
        lon: float,
        days: int = 7
    ) -> Dict:
        """Get weather forecast"""
        client = self.clients.get("weather")
        if not client:
            return {}
        
        return await client.get_forecast(lat, lon, days)
    
    async def get_place_crowdedness(self, place_id: str) -> Dict:
        """Get place crowdedness"""
        client = self.clients.get("google_maps")
        if not client:
            return {}
        
        return await client.get_place_details(place_id)
    
    async def check_availability(self, activity_id: str) -> Dict:
        """Check activity availability"""
        client = self.clients.get("booking")
        if not client:
            return {"available": None}
        
        return await client.check_availability(activity_id)


class GoogleMapsClient:
    """Google Maps MCP client"""
    
    def __init__(self, api_key: str, http_client: httpx.AsyncClient):
        self.api_key = api_key
        self.client = http_client
        self.base_url = "https://maps.googleapis.com/maps/api"
    
    async def get_directions(
        self,
        origin: Tuple[float, float],
        destination: Tuple[float, float],
        mode: str = "walking"
    ) -> Dict:
        """Get directions"""
        params = {
            "origin": f"{origin[0]},{origin[1]}",
            "destination": f"{destination[0]},{destination[1]}",
            "mode": mode,
            "key": self.api_key,
            "departure_time": "now"
        }
        
        response = await self.client.get(
            f"{self.base_url}/directions/json",
            params=params
        )
        data = response.json()
        
        if data["status"] != "OK":
            raise Exception(f"Directions API error: {data['status']}")
        
        leg = data["routes"][0]["legs"][0]
        return {
            "distance_meters": leg["distance"]["value"],
            "duration_seconds": leg["duration"]["value"],
            "steps": leg["steps"],
            "polyline": data["routes"][0]["overview_polyline"]["points"]
        }
    
    async def get_place_details(self, place_id: str) -> Dict:
        """Get place details including crowdedness"""
        params = {
            "place_id": place_id,
            "fields": "current_opening_hours,current_popularity",
            "key": self.api_key
        }
        
        response = await self.client.get(
            f"{self.base_url}/place/details/json",
            params=params
        )
        return response.json().get("result", {})


class WeatherClient:
    """OpenWeatherMap client"""
    
    def __init__(self, api_key: str, http_client: httpx.AsyncClient):
        self.api_key = api_key
        self.client = http_client
    
    async def get_forecast(self, lat: float, lon: float, days: int = 7) -> Dict:
        """Get weather forecast"""
        url = "https://api.openweathermap.org/data/2.5/forecast"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.api_key,
            "units": "metric"
        }
        
        response = await self.client.get(url, params=params)
        data = response.json()
        
        # Parse forecast
        daily = []
        for item in data.get("list", [])[::8][:days]:  # Every 8th is ~daily
            daily.append({
                "date": item.get("dt_txt"),
                "temp": item.get("main", {}).get("temp"),
                "weather": item.get("weather", [{}])[0].get("main"),
                "description": item.get("weather", [{}])[0].get("description"),
                "rain_probability": item.get("pop", 0)
            })
        
        return {
            "current": data["list"][0] if data.get("list") else None,
            "daily": daily
        }


class BookingClient:
    """Booking.com API client (placeholder)"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    async def check_availability(self, activity_id: str) -> Dict:
        """Check availability"""
        # Would implement actual Booking.com API
        return {
            "available": True,
            "price": 100.0,
            "currency": "USD"
        }


# Singleton
mcp_client = MCPClientManager()