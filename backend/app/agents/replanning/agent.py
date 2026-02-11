from typing import Dict

from langgraph.graph import END, StateGraph
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.replanning.state import ReplanningState
from app.api.v1.websocket import notify_disruption
from app.core.logging import get_logger

logger = get_logger(__name__)


class ReplanningAgent:
    """LangGraph-based replanning agent"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.workflow = self._build_workflow()
    
    def _build_workflow(self):
        """Build the state machine"""
        from app.agents.replanning.nodes import (
            assess_impact,
            evaluate_tradeoffs,
            find_alternatives,
            generate_proposal,
            apply_changes
        )
        from app.agents.replanning.edges import (
            auto_apply_check,
            decision_router
        )
        
        workflow = StateGraph(ReplanningState)
        
        # Add nodes
        workflow.add_node("assess_impact", assess_impact)
        workflow.add_node("find_alternatives", find_alternatives)
        workflow.add_node("evaluate_tradeoffs", evaluate_tradeoffs)
        workflow.add_node("generate_proposal", generate_proposal)
        workflow.add_node("apply_changes", apply_changes)
        
        # Add edges
        workflow.set_entry_point("assess_impact")
        workflow.add_conditional_edges(
            "assess_impact",
            decision_router,
            {
                "minor": "generate_proposal",
                "major": "find_alternatives",
                "critical": END
            }
        )
        workflow.add_edge("find_alternatives", "evaluate_tradeoffs")
        workflow.add_edge("evaluate_tradeoffs", "generate_proposal")
        workflow.add_conditional_edges(
            "generate_proposal",
            auto_apply_check,
            {"auto": "apply_changes", "manual": END}
        )
        workflow.add_edge("apply_changes", END)
        
        return workflow.compile()
    
    async def replan(
        self,
        trip_id: str,
        user_id: str,
        request: dict
    ) -> Dict:
        """Execute replanning workflow"""
        # Initialize state
        state = await self._initialize_state(trip_id, user_id, request)
        
        # Run workflow
        result = await self.workflow.ainvoke(state)
        
        # Notify if needed
        if result.get("requires_user_approval"):
            await notify_disruption(trip_id, {
                "type": "replanning_required",
                "changes": result["proposed_changes"]
            })
        
        return {
            "changes": result.get("proposed_changes", []),
            "auto_applied": not result.get("requires_user_approval", True),
            "requires_approval": result.get("requires_user_approval", False)
        }
    
    async def handle_disruption(
        self,
        trip_id: str,
        disruption: Dict
    ) -> Dict:
        """Handle detected disruption"""
        # Get user ID from trip
        from app.services.trip_service import TripService
        
        trip_service = TripService(self.db)
        trip = await trip_service.get_trip(trip_id)
        
        if not trip:
            return {"error": "Trip not found"}
        
        return await self.replan(
            trip_id=str(trip_id),
            user_id=str(trip.user_id),
            request={"reason": disruption.get("type"), "disruption": disruption}
        )
    
    async def _initialize_state(
        self,
        trip_id: str,
        user_id: str,
        request: dict
    ) -> ReplanningState:
        """Initialize agent state"""
        from app.services.trip_service import TripService
        
        trip_service = TripService(self.db)
        trip = await trip_service.get_trip(trip_id)
        
        return {
            "trip_id": trip_id,
            "user_id": user_id,
            "disruption": request.get("disruption", {}),
            "current_itinerary": self._serialize_itinerary(trip),
            "user_preferences": trip.user.preferences if trip else {},
            "available_alternatives": [],
            "proposed_changes": [],
            "requires_user_approval": False,
            "impact_level": "minor",
            "affected_activities": []
        }
    
    def _serialize_itinerary(self, trip) -> Dict:
        """Convert trip to serializable format"""
        if not trip:
            return {}
        
        return {
            "days": [
                {
                    "day_number": day.day_number,
                    "date": day.date.isoformat(),
                    "schedule": day.schedule
                }
                for day in trip.days
            ]
        }