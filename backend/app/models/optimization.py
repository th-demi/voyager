from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDMixin


class OptimizationResult(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "optimization_results"

    trip_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("trips.id"),
        nullable=False
    )

    # Optimization parameters
    objectives: Mapped[list] = mapped_column(JSON, default=list)  # ["cost", "experience", "time"]
    weights: Mapped[dict] = mapped_column(JSON, default=dict)

    # Solution quality
    total_cost: Mapped[float] = mapped_column(Float, default=0.0)
    total_experience_score: Mapped[float] = mapped_column(Float, default=0.0)
    total_time: Mapped[int] = mapped_column(Integer, default=0)  # minutes
    pareto_rank: Mapped[int] = mapped_column(Integer, default=1)

    # The solution
    solution_data: Mapped[dict] = mapped_column(
        JSON,
        default=dict
        # {days: [{activities: [], metrics: {}}]}
    )

    # Trade-off analysis
    trade_offs: Mapped[dict] = mapped_column(
        JSON,
        default=dict
        # {vs_solution_id: {cost_delta, experience_delta, time_delta}}
    )

    # Metadata
    algorithm: Mapped[str] = mapped_column(String(50), default="ortools")
    solve_time_ms: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default="optimal")  # optimal, feasible, infeasible

    def __repr__(self) -> str:
        return f"<OptimizationResult(trip={self.trip_id}, rank={self.pareto_rank})>"