from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class OptimizationRequest(BaseModel):
    objectives: List[str] = Field(
        default=["experience", "cost", "time"],
        min_length=1,
        max_length=4
    )
    fixed_activities: List[str] = Field(default=[])  # IDs of activities that must be included
    locked_days: List[int] = Field(default=[])  # Day numbers that shouldn't change
    max_solutions: int = Field(default=5, ge=1, le=10)


class ParetoSolution(BaseModel):
    rank: int
    total_cost: float
    total_experience_score: float
    total_time: int
    comfort_score: float
    novelty_score: float
    itinerary: List[dict]  # Simplified day structure
    trade_offs: Dict[str, float]  # Compared to rank 1 solution


class OptimizationResponse(BaseModel):
    trip_id: str
    solutions: List[ParetoSolution]
    recommended_solution: int = Field(..., description="Index of recommended solution")
    solve_time_ms: int
    status: str  # optimal, feasible, infeasible
    message: Optional[str] = None