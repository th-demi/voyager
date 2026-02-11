from typing import Dict, List, Optional, TypedDict


class ReplanningState(TypedDict):
    """State for replanning agent"""
    trip_id: str
    user_id: str
    disruption: Dict
    current_itinerary: Dict
    user_preferences: Dict
    available_alternatives: List[Dict]
    proposed_changes: List[Dict]
    requires_user_approval: bool
    impact_level: str  # minor, major, critical
    affected_activities: List[Dict]