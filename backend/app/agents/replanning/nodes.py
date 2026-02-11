from typing import Dict

from app.agents.replanning.state import ReplanningState
from app.core.logging import get_logger
from app.mcp.client import mcp_client
from app.rag.vectorstore import get_vectorstore
from app.services.rag_service import RAGService

logger = get_logger(__name__)


async def assess_impact(state: ReplanningState) -> ReplanningState:
    """Assess severity of disruption"""
    disruption = state["disruption"]
    disruption_type = disruption.get("type")
    
    if disruption_type == "weather":
        severity = disruption.get("severity", "medium")
        if severity == "severe":
            state["impact_level"] = "major"
        else:
            state["impact_level"] = "minor"
    
    elif disruption_type == "transport":
        delay = disruption.get("delay_minutes", 0)
        if delay > 120:
            state["impact_level"] = "critical"
        elif delay > 30:
            state["impact_level"] = "major"
        else:
            state["impact_level"] = "minor"
    
    elif disruption_type == "closure":
        state["impact_level"] = "major"
    
    # Identify affected activities
    state["affected_activities"] = _find_affected_activities(
        state["current_itinerary"],
        disruption
    )
    
    logger.info(f"Assessed impact: {state['impact_level']}")
    return state


async def find_alternatives(state: ReplanningState) -> ReplanningState:
    """Find alternative activities"""
    disruption = state["disruption"]
    affected = state["affected_activities"]
    alternatives = []
    
    for activity in affected:
        if disruption.get("type") == "weather":
            # Find indoor alternatives
            indoor = await _find_indoor_alternatives(
                activity,
                state["user_preferences"]
            )
            alternatives.extend(indoor)
        
        elif disruption.get("type") == "transport":
            # Find alternative routes
            routes = await _find_alternative_routes(activity)
            alternatives.append({"type": "route", "options": routes})
    
    state["available_alternatives"] = alternatives
    return state


async def evaluate_tradeoffs(state: ReplanningState) -> ReplanningState:
    """Evaluate trade-offs of alternatives"""
    scored = []
    
    for alt in state["available_alternatives"]:
        score = _score_alternative(alt, state["user_preferences"])
        scored.append({**alt, "score": score})
    
    # Sort by score
    scored.sort(key=lambda x: x["score"], reverse=True)
    state["available_alternatives"] = scored
    
    return state


async def generate_proposal(state: ReplanningState) -> ReplanningState:
    """Generate change proposal"""
    changes = []
    
    for i, activity in enumerate(state["affected_activities"]):
        replacement = None
        if i < len(state["available_alternatives"]):
            replacement = state["available_alternatives"][i]
        
        changes.append({
            "original": activity,
            "replacement": replacement,
            "reason": state["disruption"].get("details", "Unknown"),
            "impact": _calculate_impact(activity, replacement)
        })
    
    state["proposed_changes"] = changes
    
    # Determine if auto-apply is possible
    auto_apply_threshold = 2  # Max changes to auto-apply
    max_cost_increase = 50  # Max cost increase to auto-apply
    
    state["requires_user_approval"] = (
        len(changes) > auto_apply_threshold or
        any(c["impact"].get("cost_delta", 0) > max_cost_increase for c in changes)
    )
    
    return state


async def apply_changes(state: ReplanningState) -> ReplanningState:
    """Apply approved changes to itinerary"""
    # Persist changes to database
    logger.info(f"Applying {len(state['proposed_changes'])} changes")
    
    # Update itinerary in DB
    # This would call the itinerary service
    
    return state


def _find_affected_activities(itinerary: Dict, disruption: Dict) -> list:
    """Find activities affected by disruption"""
    affected = []
    # Implementation based on disruption type
    return affected


async def _find_indoor_alternatives(activity: Dict, preferences: Dict) -> list:
    """Find indoor alternatives for weather disruptions"""
    vectorstore = get_vectorstore()
    
    results = await vectorstore.asimilarity_search(
        query=f"indoor activities similar to {activity.get('name')}",
        k=3,
        filter={"indoor": True}
    )
    
    return [{"type": "activity", "details": r.page_content} for r in results]


async def _find_alternative_routes(activity: Dict) -> list:
    """Find alternative transport routes"""
    try:
        # Use Google Maps MCP
        routes = await mcp_client.get_directions(
            origin=activity.get("from"),
            destination=activity.get("to"),
            mode="transit"
        )
        return [routes]
    except Exception as e:
        logger.error(f"Failed to find routes: {e}")
        return []


def _score_alternative(alternative: Dict, preferences: Dict) -> float:
    """Score how well alternative matches preferences"""
    score = 0.0
    
    # Preference matching logic
    # This would be more sophisticated in production
    
    return score


def _calculate_impact(original: Dict, replacement: Dict) -> Dict:
    """Calculate impact of change"""
    return {
        "cost_delta": 0,
        "time_delta": 0,
        "quality_delta": 0
    }