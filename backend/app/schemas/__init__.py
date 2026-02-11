from app.schemas.user import UserCreate, UserResponse, UserUpdate, UserPreferences
from app.schemas.trip import TripCreate, TripResponse, TripUpdate, TripConstraints
from app.schemas.itinerary import (
    ItineraryDayResponse,
    ActivitySlot,
    ScheduleUpdate,
    ReplanRequest
)
from app.schemas.destination import (
    DestinationResponse,
    DestinationSearch,
    ActivityResponse
)
from app.schemas.optimization import (
    OptimizationRequest,
    OptimizationResponse,
    ParetoSolution
)
from app.schemas.common import PaginationParams, PaginatedResponse, ErrorResponse

__all__ = [
    "UserCreate",
    "UserResponse",
    "UserUpdate",
    "UserPreferences",
    "TripCreate",
    "TripResponse",
    "TripUpdate",
    "TripConstraints",
    "ItineraryDayResponse",
    "ActivitySlot",
    "ScheduleUpdate",
    "ReplanRequest",
    "DestinationResponse",
    "DestinationSearch",
    "ActivityResponse",
    "OptimizationRequest",
    "OptimizationResponse",
    "ParetoSolution",
    "PaginationParams",
    "PaginatedResponse",
    "ErrorResponse",
]