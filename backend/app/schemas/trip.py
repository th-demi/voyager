from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field, model_validator


class TripConstraints(BaseModel):
    budget_total: Optional[float] = None
    budget_daily: Optional[float] = None
    must_see: List[str] = Field(default=[])
    avoid: List[str] = Field(default=[])
    fixed_activities: List[dict] = Field(default=[])
    dietary_requirements: List[str] = Field(default=[])
    accessibility_requirements: List[str] = Field(default=[])


class TripOptimizationWeights(BaseModel):
    cost: float = Field(default=0.20, ge=0, le=1)
    experience_quality: float = Field(default=0.35, ge=0, le=1)
    time_efficiency: float = Field(default=0.25, ge=0, le=1)
    comfort: float = Field(default=0.15, ge=0, le=1)
    novelty: float = Field(default=0.05, ge=0, le=1)

    @model_validator(mode="after")
    def check_sum(self):
        total = self.cost + self.experience_quality + self.time_efficiency + self.comfort + self.novelty
        if abs(total - 1.0) > 0.01:
            raise ValueError("Weights must sum to 1.0")
        return self


class TripBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    start_date: date
    end_date: date
    timezone: str = "UTC"


class TripCreate(TripBase):
    destination_id: Optional[str] = None
    destination_name: Optional[str] = None  # For creating new destination
    constraints: TripConstraints = Field(default_factory=TripConstraints)
    optimization_weights: TripOptimizationWeights = Field(default_factory=TripOptimizationWeights)

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date must be after start date")
        if (self.end_date - self.start_date).days > 30:
            raise ValueError("Trip cannot be longer than 30 days")
        return self


class TripUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    constraints: Optional[TripConstraints] = None
    optimization_weights: Optional[TripOptimizationWeights] = None


class TripResponse(TripBase):
    id: str
    user_id: str
    destination_id: Optional[str]
    status: str
    constraints: TripConstraints
    optimization_weights: TripOptimizationWeights
    duration_days: int
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True