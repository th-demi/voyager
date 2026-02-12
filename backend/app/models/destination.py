import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import JSON, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.config import settings
from app.core.database import Base
from app.models.base import TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from app.models.trip import Activity


class Destination(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "destinations"

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    country: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    region: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Geocoding
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    bounding_box: Mapped[Optional[dict]] = mapped_column(
        JSON,
        nullable=True
    )  # {north, south, east, west}

    # Content
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    history: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    culture: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cuisine: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    practical_info: Mapped[dict] = mapped_column(
        JSON,
        default=dict
        # {timezone, currency, language, emergency_numbers, voltage, tipping}
    )

    # Vector embedding for semantic search
    embedding: Mapped[Optional[list]] = mapped_column(
        Vector(settings.VECTOR_DIMENSION),
        nullable=True
    )

    # Taxonomy
    tags: Mapped[List[str]] = mapped_column(JSON, default=list)
    best_for: Mapped[List[str]] = mapped_column(JSON, default=list)  # couples, families, solo, etc.
    difficulty_level: Mapped[str] = mapped_column(String(20), default="easy")

    # Seasonal data
    best_time_to_visit: Mapped[List[dict]] = mapped_column(
        JSON,
        default=list
        # [{months: [1,2,3], weather: "mild", crowds: "low", prices: "moderate"}]
    )
    seasonal_events: Mapped[List[dict]] = mapped_column(
        JSON,
        default=list
        # [{name, start_date, end_date, description, type}]
    )

    # Safety
    safety_rating: Mapped[float] = mapped_column(Float, default=4.0)
    safety_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Media
    photos: Mapped[List[str]] = mapped_column(JSON, default=list)
    primary_photo: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Source
    source: Mapped[str] = mapped_column(String(50), default="manual")
    external_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Relationships
    activities: Mapped[List["Activity"]] = relationship("Activity", lazy="selectin")
    reviews: Mapped[List["Review"]] = relationship("Review", lazy="selectin", cascade="all, delete-orphan")
    guides: Mapped[List["DestinationGuide"]] = relationship("DestinationGuide", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Destination(id={self.id}, name={self.name}, country={self.country})>"


class Review(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "reviews"

    destination_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("destinations.id"),
        nullable=False
    )

    # Source
    source: Mapped[str] = mapped_column(String(50), nullable=False)  # google, tripadvisor, yelp
    external_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    author: Mapped[str] = mapped_column(String(255), nullable=False)
    author_avatar: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Content
    content: Mapped[str] = mapped_column(Text, nullable=False)
    rating: Mapped[float] = mapped_column(Float, nullable=False)
    visit_date: Mapped[Optional[str]] = mapped_column(String(7), nullable=True)  # YYYY-MM

    # Aspect-based sentiment (extracted via NLP)
    aspects: Mapped[dict] = mapped_column(
        JSON,
        default=lambda: {
            "food": {"score": 0, "mentions": 0},
            "safety": {"score": 0, "mentions": 0},
            "value": {"score": 0, "mentions": 0},
            "cleanliness": {"score": 0, "mentions": 0},
            "service": {"score": 0, "mentions": 0},
            "location": {"score": 0, "mentions": 0},
        }
    )

    # Quality metrics
    authenticity_score: Mapped[float] = mapped_column(Float, default=0.5)  # ML-based spam detection
    helpful_count: Mapped[int] = mapped_column(Integer, default=0)
    language: Mapped[str] = mapped_column(String(10), default="en")

    def __repr__(self) -> str:
        return f"<Review(id={self.id}, rating={self.rating})>"


class DestinationGuide(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "destination_guides"

    destination_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("destinations.id"),
        nullable=False
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    content_type: Mapped[str] = mapped_column(String(50), default="general")  # general, food, safety, etc.

    # Chunking for RAG
    chunk_index: Mapped[int] = mapped_column(Integer, default=0)
    total_chunks: Mapped[int] = mapped_column(Integer, default=1)

    # Embedding
    embedding: Mapped[Optional[list]] = mapped_column(
        Vector(settings.VECTOR_DIMENSION),
        nullable=True
    )

    # Metadata
    source: Mapped[str] = mapped_column(String(50), default="generated")
    language: Mapped[str] = mapped_column(String(10), default="en")

    def __repr__(self) -> str:
        return f"<DestinationGuide(id={self.id}, title={self.title})>"