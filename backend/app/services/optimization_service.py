from datetime import datetime, timedelta
from typing import List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.optimization import OptimizationResult
from app.models.trip import Activity, ItineraryDay, Trip
from app.schemas.optimization import ParetoSolution
from app.services.base import BaseService

logger = get_logger(__name__)


class OptimizationService(BaseService[OptimizationResult]):
    """Multi-objective itinerary optimization"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.engine = None  # Lazy init
    
    def _get_engine(self):
        """Lazy initialization of optimization engine"""
        if self.engine is None:
            from app.agents.optimization.engine import TripOptimizer
            self.engine = TripOptimizer()
        return self.engine
    
    async def optimize(
        self,
        trip_id: UUID,
        user_id: UUID,
        objectives: List[str],
        fixed_activities: List[str] = None,
        max_solutions: int = 5
    ) -> List[ParetoSolution]:
        """Run multi-objective optimization"""
        # Get trip with days
        from app.services.trip_service import TripService
        trip_service = TripService(self.db)
        trip = await trip_service.get_trip(trip_id, user_id)
        
        if not trip:
            raise ValueError("Trip not found")
        
        # Get available activities
        activities = await self._get_available_activities(trip)
        
        # Run optimization
        engine = self._get_engine()
        
        solutions = engine.pareto_optimize(
            activities=activities,
            days=trip.days,
            objectives=objectives,
            weights=trip.optimization_weights,
            constraints=trip.constraints,
            fixed_activities=fixed_activities or [],
            max_solutions=max_solutions
        )
        
        # Save results
        for i, sol in enumerate(solutions):
            result = OptimizationResult(
                trip_id=trip_id,
                objectives=objectives,
                weights=trip.optimization_weights,
                total_cost=sol.total_cost,
                total_experience_score=sol.total_experience_score,
                total_time=sol.total_time,
                pareto_rank=i + 1,
                solution_data=sol.itinerary,
                algorithm="ortools",
                status="optimal"
            )
            self.db.add(result)
        
        await self.commit()
        
        return solutions
    
    async def generate_initial_schedule(
        self,
        trip: Trip,
        activities: List[Activity]
    ) -> None:
        """Generate initial schedule for new trip"""
        engine = self._get_engine()
        
        # Single objective optimization for initial plan
        solution = engine.solve_vrp(
            activities=activities,
            days=trip.days,
            constraints={
                "daily_time_budget": 10 * 60,  # 10 hours
                "start_time": 9 * 60,  # 9 AM
                "end_time": 21 * 60,  # 9 PM
            }
        )
        
        # Apply to days
        for day_num, day_schedule in solution.get("days", {}).items():
            day = next((d for d in trip.days if d.day_number == day_num), None)
            if day:
                day.schedule = day_schedule
                day.total_cost = sum(
                    s.get("cost", 0) for s in day_schedule
                )
        
        trip.last_optimized_at = datetime.utcnow()
        await self.commit()
    
    async def get_results(
        self,
        trip_id: UUID,
        user_id: UUID
    ) -> List[OptimizationResult]:
        """Get optimization history"""
        result = await self.db.execute(
            select(OptimizationResult)
            .where(OptimizationResult.trip_id == trip_id)
            .order_by(OptimizationResult.created_at.desc())
        )
        return result.scalars().all()
    
    async def apply_solution(
        self,
        trip_id: UUID,
        user_id: UUID,
        solution_index: int
    ) -> Trip:
        """Apply optimization solution to trip"""
        # Get solution
        result = await self.db.execute(
            select(OptimizationResult)
            .where(
                OptimizationResult.trip_id == trip_id,
                OptimizationResult.pareto_rank == solution_index + 1
            )
        )
        opt_result = result.scalar_one_or_none()
        
        if not opt_result:
            raise ValueError("Solution not found")
        
        # Apply to trip
        from app.services.trip_service import TripService
        trip_service = TripService(self.db)
        trip = await trip_service.get_trip(trip_id, user_id)
        
        # Update days with solution
        for day_data in opt_result.solution_data.get("days", []):
            day = next(
                (d for d in trip.days if d.day_number == day_data["day_number"]),
                None
            )
            if day:
                day.schedule = day_data["activities"]
                day.total_cost = day_data.get("metrics", {}).get("cost", 0)
        
        await self.commit()
        return trip
    
    async def _get_available_activities(self, trip: Trip) -> List[Activity]:
        """Get activities available for trip destination"""
        if not trip.destination_id:
            return []
        
        result = await self.db.execute(
            select(Activity)
            .where(Activity.destination_id == trip.destination_id)
        )
        return result.scalars().all()