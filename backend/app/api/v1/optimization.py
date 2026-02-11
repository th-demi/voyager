from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.api.deps import RequireAuth, get_db
from app.core.logging import get_logger
from app.schemas.optimization import OptimizationRequest, OptimizationResponse, ParetoSolution
from app.services.optimization_service import OptimizationService

logger = get_logger(__name__)
router = APIRouter()


@router.post("/trip/{trip_id}", response_model=OptimizationResponse)
async def optimize_trip(
    trip_id: UUID,
    request: OptimizationRequest,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Run multi-objective optimization for trip"""
    opt_service = OptimizationService(db)
    
    solutions = await opt_service.optimize(
        trip_id=trip_id,
        user_id=UUID(current_user["id"]),
        objectives=request.objectives,
        fixed_activities=request.fixed_activities,
        max_solutions=request.max_solutions
    )
    
    return OptimizationResponse(
        trip_id=str(trip_id),
        solutions=solutions,
        recommended_solution=0 if solutions else None,
        solve_time_ms=0,  # Would track actual time
        status="optimal" if solutions else "infeasible"
    )


@router.get("/trip/{trip_id}/solutions")
async def list_optimization_results(
    trip_id: UUID,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """List previous optimization results"""
    opt_service = OptimizationService(db)
    results = await opt_service.get_results(trip_id, UUID(current_user["id"]))
    return results


@router.post("/trip/{trip_id}/apply/{solution_index}")
async def apply_solution(
    trip_id: UUID,
    solution_index: int,
    current_user: dict = Depends(RequireAuth),
    db: AsyncSession = Depends(get_db)
):
    """Apply specific optimization solution to trip"""
    opt_service = OptimizationService(db)
    updated_trip = await opt_service.apply_solution(
        trip_id=trip_id,
        user_id=UUID(current_user["id"]),
        solution_index=solution_index
    )
    
    logger.info("Optimization solution applied", trip_id=str(trip_id), solution=solution_index)
    return updated_trip


@router.post("/compare")
async def compare_solutions(
    solutions: List[ParetoSolution]
):
    """Compare multiple Pareto solutions"""
    # Generate comparison matrix
    comparison = []
    for i, sol1 in enumerate(solutions):
        for j, sol2 in enumerate(solutions):
            if i < j:
                comparison.append({
                    "solution_a": i,
                    "solution_b": j,
                    "trade_offs": {
                        "cost": sol2.total_cost - sol1.total_cost,
                        "experience": sol2.total_experience_score - sol1.total_experience_score,
                        "time": sol2.total_time - sol1.total_time
                    }
                })
    
    return {"comparisons": comparison}