import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import JSON, Boolean, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.trip import Trip


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    # Profile information
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    phone_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    timezone: Mapped[str] = mapped_column(String(50), default="UTC")
    currency_preference: Mapped[str] = mapped_column(String(3), default="USD")

    # Travel preferences (structured JSON)
    preferences: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "budget_level": "moderate",
            "travel_styles": ["cultural", "foodie"],
            "activity_intensity": "moderate",
            "preferred_transport": ["walking", "public_transit"],
            "accommodation_types": ["hotel", "airbnb"],
            "dietary_restrictions": [],
            "accessibility_needs": [],
            "languages": ["en"],
            "risk_tolerance": "medium",
            "planning_style": "balanced",
            "social_preference": "couple",
            "pace_preference": "moderate",
        }
    )

    # Behavioral learning data
    behavior_profile: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "avg_attraction_time": {},
            "preferred_visit_times": {},
            "repeat_patterns": [],
            "spontaneity_score": 0.5,
            "adaptability_score": 0.5,
        }
    )

    # Relationships
    trips: Mapped[List["Trip"]] = relationship("Trip", back_populates="user", lazy="selectin")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email})>"