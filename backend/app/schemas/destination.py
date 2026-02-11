from typing import List, Optional

from pydantic import BaseModel, Field


class DestinationSearch(BaseModel):
    query: str = Field(..., min_length=2)
    season: Optional[str] = None
    budget: Optional[str] = None
    styles: List[str] = Field(default=[])
    limit: int = Field(default=10, ge=1, le=50)


class DestinationResponse(BaseModel):
    id: str
    name: str
    country: str
    region: Optional[str]
    city: Optional[str]
    latitude: float
    longitude: float
    description: Optional[str]
    tags: List[str]
    best_for: List[str]
    best_time_to_visit: List[dict]
    safety_rating: float
    photos: List[str]
    primary_photo: Optional[str]


class ActivityResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    activity_type: str
    latitude: float
    longitude: float
    address: Optional[str]
    typical_duration: int
    cost_estimate: float
    currency: str
    price_level: Optional[int]
    booking_required: bool
    tags: List[str]
    indoor: Optional[bool]
    avg_rating: Optional[float]
    review_count: int
    photos: List[str]
    primary_photo: Optional[str]