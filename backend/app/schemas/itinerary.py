from datetime import time
from typing import List, Optional

from pydantic import BaseModel, Field


class ActivitySlot(BaseModel):
    id: str
    activity_id: Optional[str] = None
    type: str = Field(..., pattern="^(activity|transport|meal|free_time)$")
    name: str
    start_time: str  # HH:MM format
    end_time: str
    duration_minutes: int
    status: str = Field(default="planned", pattern="^(planned|confirmed|completed|cancelled)$")
    cost: float = 0.0
    location: Optional[dict] = None  # {lat, lng, address}
    booking_ref: Optional[str] = None
    notes: Optional[str] = None
    weather_dependent: bool = False


class ItineraryDayResponse(BaseModel):
    id: str
    day_number: int
    date: str
    start_time: str
    end_time: str
    energy_target: int
    meal_times: dict
    schedule: List[ActivitySlot]
    total_cost: float
    total_travel_time: int
    total_walking_distance: float
    backup_activities: List[dict] = []


class ScheduleUpdate(BaseModel):
    day_id: str
    schedule: List[ActivitySlot]


class ReplanRequest(BaseModel):
    reason: str
    affected_day_ids: List[str] = []
    preserve_activities: List[str] = []  # Activity IDs to keep
    preferences_override: Optional[dict] = None  # Temporary preference changes


class DisruptionAlert(BaseModel):
    type: str  # weather, transport, closure, etc.
    severity: str  # low, medium, high, critical
    message: str
    affected_activities: List[str]
    suggested_actions: List[str]
    auto_resolved: bool = False