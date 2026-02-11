from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserPreferences(BaseModel):
    budget_level: str = Field(default="moderate", pattern="^(budget|moderate|luxury|ultra_luxury)$")
    travel_styles: List[str] = Field(default=["cultural", "foodie"])
    activity_intensity: str = Field(default="moderate", pattern="^(relaxed|moderate|intense)$")
    preferred_transport: List[str] = Field(default=["walking", "public_transit"])
    accommodation_types: List[str] = Field(default=["hotel", "airbnb"])
    dietary_restrictions: List[str] = Field(default=[])
    accessibility_needs: List[str] = Field(default=[])
    languages: List[str] = Field(default=["en"])
    risk_tolerance: str = Field(default="medium", pattern="^(low|medium|high)$")
    planning_style: str = Field(default="balanced", pattern="^(planner|balanced|spontaneous)$")
    social_preference: str = Field(default="couple", pattern="^(solo|couple|family|group)$")
    pace_preference: str = Field(default="moderate", pattern="^(slow|moderate|fast)$")

    @field_validator("travel_styles")
    @classmethod
    def validate_styles(cls, v):
        allowed = {"adventure", "relaxation", "cultural", "foodie", "nightlife", 
                   "nature", "shopping", "history", "art", "family", "romantic", "solo"}
        invalid = set(v) - allowed
        if invalid:
            raise ValueError(f"Invalid travel styles: {invalid}")
        return v


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None
    timezone: str = "UTC"
    currency_preference: str = "USD"


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    timezone: Optional[str] = None
    currency_preference: Optional[str] = None
    preferences: Optional[UserPreferences] = None
    avatar_url: Optional[str] = None
    phone_number: Optional[str] = None


class UserResponse(UserBase):
    id: str
    is_active: bool
    is_verified: bool
    preferences: UserPreferences
    created_at: str

    class Config:
        from_attributes = True