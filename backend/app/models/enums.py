import enum


class TripStatus(str, enum.Enum):
    PLANNING = "planning"
    DRAFT = "draft"
    BOOKED = "booked"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ActivityType(str, enum.Enum):
    SIGHTSEEING = "sightseeing"
    MUSEUM = "museum"
    RESTAURANT = "restaurant"
    CAFE = "cafe"
    BAR = "bar"
    NATURE = "nature"
    SHOPPING = "shopping"
    ENTERTAINMENT = "entertainment"
    TRANSPORT = "transport"
    ACCOMMODATION = "accommodation"
    TOUR = "tour"
    WELLNESS = "wellness"
    NIGHTLIFE = "nightlife"


class BudgetLevel(str, enum.Enum):
    BUDGET = "budget"
    MODERATE = "moderate"
    LUXURY = "luxury"
    ULTRA_LUXURY = "ultra_luxury"


class TravelStyle(str, enum.Enum):
    ADVENTURE = "adventure"
    RELAXATION = "relaxation"
    CULTURAL = "cultural"
    FOODIE = "foodie"
    NIGHTLIFE = "nightlife"
    NATURE = "nature"
    SHOPPING = "shopping"
    HISTORY = "history"
    ART = "art"
    FAMILY = "family"
    ROMANTIC = "romantic"
    SOLO = "solo"


class TransportMode(str, enum.Enum):
    WALKING = "walking"
    PUBLIC_TRANSIT = "public_transit"
    TAXI = "taxi"
    RIDESHARE = "rideshare"
    RENTAL_CAR = "rental_car"
    BIKE = "bike"
    SCOOTER = "scooter"


class WeatherCondition(str, enum.Enum):
    SUNNY = "sunny"
    CLOUDY = "cloudy"
    RAINY = "rainy"
    SNOWY = "snowy"
    WINDY = "windy"
    HOT = "hot"
    COLD = "cold"