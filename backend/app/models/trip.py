import uuid
from datetime import date, datetime, time
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, Interval, String, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDMixin
from app.models.enums import TripStatus, ActivityType, TransportMode

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.destination import Destination


class Trip(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "trips"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False
    )
    destination_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("destinations.id"),
        nullable=True
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[TripStatus] = mapped_column(
        SQLEnum(TripStatus),
        default=TripStatus.PLANNING,
        nullable=False
    )

    # Dates
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    timezone: Mapped[str] = mapped_column(String(50), default="UTC")

    # Trip constraints
    constraints: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "budget_total": None,
            "budget_daily": None,
            "must_see": [],
            "avoid": [],
            "fixed_activities": [],
            "dietary_requirements": [],
            "accessibility_requirements": [],
        }
    )

    # Optimization weights (for multi-objective optimization)
    optimization_weights: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "cost": 0.20,
            "experience_quality": 0.35,
            "time_efficiency": 0.25,
            "comfort": 0.15,
            "novelty": 0.05,
        }
    )

    # Real-time state
    current_location: Mapped[Optional[dict]] = mapped_column(
        JSON,
        nullable=True
    )  # {lat, lng, timestamp}
    active_disruptions: Mapped[List[dict]] = mapped_column(
        JSON,
        default=list
    )
    last_optimized_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="trips")
    destination: Mapped[Optional["Destination"]] = relationship("Destination", lazy="selectin")
    days: Mapped[List["ItineraryDay"]] = relationship(
        "ItineraryDay",
        back_populates="trip",
        order_by="ItineraryDay.day_number",
        lazy="selectin",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Trip(id={self.id}, title={self.title}, status={self.status})>"

    @property
    def duration_days(self) -> int:
        return (self.end_date - self.start_date).days + 1


class ItineraryDay(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "itinerary_days"

    trip_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("trips.id"),
        nullable=False
    )
    day_number: Mapped[int] = mapped_column(Integer, nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)

    # Daily parameters
    start_time: Mapped[time] = mapped_column(DateTime, default=time(9, 0))
    end_time: Mapped[time] = mapped_column(DateTime, default=time(21, 0))
    energy_target: Mapped[int] = mapped_column(Integer, default=100)  # 0-100

    # Meal preferences for this day
    meal_times: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "breakfast": "08:00",
            "lunch": "13:00",
            "dinner": "19:00",
        }
    )

    # Computed metrics
    total_cost: Mapped[float] = mapped_column(Float, default=0.0)
    total_travel_time: Mapped[int] = mapped_column(Integer, default=0)  # minutes
    total_walking_distance: Mapped[float] = mapped_column(Float, default=0.0)  # km

    # The schedule (ordered list of activity slots)
    schedule: Mapped[List[dict]] = mapped_column(
        JSON,
        default=list
        # Structure: [{
        #   "id": str, "activity_id": str, "type": "activity|transport|meal",
        #   "start_time": "HH:MM", "end_time": "HH:MM",
        #   "status": "planned|confirmed|completed|cancelled",
        #   "booking_ref": str, "notes": str
        # }]
    )

    # Backup options for this day
    backup_activities: Mapped[List[dict]] = mapped_column(JSON, default=list)

    # Relationships
    trip: Mapped["Trip"] = relationship("Trip", back_populates="days")
    activities: Mapped[List["Activity"]] = relationship(
        "Activity",
        secondary="day_activities",
        lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<ItineraryDay(day={self.day_number}, trip={self.trip_id})>"


class Activity(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "activities"

    destination_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("destinations.id"),
        nullable=True
    )

    # Basic info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    activity_type: Mapped[ActivityType] = mapped_column(SQLEnum(ActivityType), nullable=False)

    # Location
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    address: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    place_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)

    # Temporal
    typical_duration: Mapped[int] = mapped_column(Integer, default=60)  # minutes
    opening_hours: Mapped[dict] = mapped_column(
        JSON,
        default=dict
        # {day_of_week: {open: "HH:MM", close: "HH:MM", is_24h: false}}
    )
    best_times: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Costs
    cost_estimate: Mapped[float] = mapped_column(Float, default=0.0)
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    price_level: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # 1-4

    # Booking
    booking_required: Mapped[bool] = mapped_column(default=False)
    booking_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    cancellation_policy: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Categorization
    tags: Mapped[List[str]] = mapped_column(JSON, default=list)
    indoor: Mapped[Optional[bool]] = mapped_column(default=None)
    weather_suitable: Mapped[List[str]] = mapped_column(
        JSON,
        default=lambda: ["sunny", "cloudy"]
    )
    energy_level: Mapped[str] = mapped_column(String(20), default="moderate")  # low, moderate, high

    # Quality metrics
    avg_rating: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    popularity_score: Mapped[float] = mapped_column(Float, default=0.0)  # 0-100
    authenticity_score: Mapped[float] = mapped_column(Float, default=0.5)  # ML-based

    # Media
    photos: Mapped[List[str]] = mapped_column(JSON, default=list)
    primary_photo: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Source
    source: Mapped[str] = mapped_column(String(50), default="manual")  # manual, google, yelp, etc.
    external_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)

    def __repr__(self) -> str:
        return f"<Activity(id={self.id}, name={self.name}, type={self.activity_type})>"

    def is_open_at(self, check_time: time, day_of_week: int) -> bool:
        """Check if activity is open at given time"""
        hours = self.opening_hours.get(str(day_of_week))
        if not hours:
            return True  # Assume open if no data
        
        if hours.get("is_24h"):
            return True
        
        open_time = datetime.strptime(hours["open"], "%H:%M").time()
        close_time = datetime.strptime(hours["close"], "%H:%M").time()
        return open_time <= check_time <= close_time


# Association table for day-activities (many-to-many with extra data)
day_activities = Base.metadata.tables.get("day_activities") or type(
    "day_activities",
    (Base,),
    {
        "__tablename__": "day_activities",
        "day_id": mapped_column(UUID(as_uuid=True), ForeignKey("itinerary_days.id"), primary_key=True),
        "activity_id": mapped_column(UUID(as_uuid=True), ForeignKey("activities.id"), primary_key=True),
        "scheduled_start": mapped_column(DateTime, nullable=True),
        "scheduled_end": mapped_column(DateTime, nullable=True),
        "actual_start": mapped_column(DateTime, nullable=True),
        "actual_end": mapped_column(DateTime, nullable=True),
        "status": mapped_column(String(50), default="planned"),
        "user_rating": mapped_column(Integer, nullable=True),
        "user_notes": mapped_column(Text, nullable=True),
    }
)