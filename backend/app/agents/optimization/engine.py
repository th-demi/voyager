from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ActivityNode:
    id: str
    name: str
    duration: int  # minutes
    cost: float
    score: float
    opening_time: int  # minutes from midnight
    closing_time: int
    latitude: float
    longitude: float
    indoor: bool
    must_see: bool = False


class TripOptimizer:
    """OR-Tools based trip optimizer"""
    
    def __init__(self):
        self.speeds = {
            "walking": 5,
            "transit": 25,
            "driving": 30
        }
    
    def solve_vrp(
        self,
        activities: List[ActivityNode],
        days: List,
        constraints: Dict
    ) -> Dict:
        """Solve Vehicle Routing Problem with Time Windows"""
        if not activities:
            return {"days": {}}
        
        # Group activities by day
        day_schedules = {}
        
        for day in days:
            day_activities = self._select_activities_for_day(
                activities,
                day,
                constraints
            )
            
            if day_activities:
                schedule = self._optimize_day(
                    day_activities,
                    day,
                    constraints
                )
                day_schedules[day.day_number] = schedule
        
        return {"days": day_schedules}
    
    def pareto_optimize(
        self,
        activities: List[ActivityNode],
        days: List,
        objectives: List[str],
        weights: Dict,
        constraints: Dict,
        fixed_activities: List[str],
        max_solutions: int
    ) -> List:
        """Generate Pareto frontier of optimal solutions"""
        from app.schemas.optimization import ParetoSolution
        
        solutions = []
        
        # Generate different weight combinations
        weight_sets = self._generate_weight_sets(objectives, max_solutions)
        
        for w_set in weight_sets:
            solution = self._optimize_weighted(
                activities,
                days,
                w_set,
                constraints,
                fixed_activities
            )
            
            if solution:
                solutions.append(ParetoSolution(
                    rank=0,  # Will be set after filtering
                    total_cost=solution["cost"],
                    total_experience_score=solution["experience"],
                    total_time=solution["time"],
                    comfort_score=solution.get("comfort", 0),
                    novelty_score=solution.get("novelty", 0),
                    itinerary=solution["itinerary"],
                    trade_offs={}
                ))
        
        # Filter to Pareto frontier
        return self._filter_pareto(solutions)
    
    def _optimize_day(
        self,
        activities: List[ActivityNode],
        day,
        constraints: Dict
    ) -> Dict:
        """Optimize single day"""
        # Create routing model
        num_activities = len(activities)
        
        manager = pywrapcp.RoutingIndexManager(
            num_activities + 2,  # +2 for start/end
            1,  # One vehicle
            [num_activities],  # Start
            [num_activities + 1]  # End
        )
        
        routing = pywrapcp.RoutingModel(manager)
        
        # Distance callback
        distance_matrix = self._create_distance_matrix(activities)
        
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return distance_matrix[from_node][to_node]
        
        transit_callback = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback)
        
        # Time windows
        time = "Time"
        routing.AddDimension(
            transit_callback,
            30,  # Slack
            constraints.get("daily_time_budget", 600),
            False,
            time
        )
        
        time_dimension = routing.GetDimensionOrDie(time)
        
        # Add time windows for activities
        for i, activity in enumerate(activities):
            index = manager.NodeToIndex(i)
            time_dimension.CumulVar(index).SetRange(
                activity.opening_time,
                activity.closing_time - activity.duration
            )
        
        # Solve
        search_params = pywrapcp.DefaultRoutingSearchParameters()
        search_params.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_params.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        
        solution = routing.SolveWithParameters(search_params)
        
        if solution:
            return self._extract_solution(
                manager,
                routing,
                solution,
                activities,
                day
            )
        
        return {"activities": [], "metrics": {}}
    
    def _create_distance_matrix(
        self,
        activities: List[ActivityNode]
    ) -> List[List[int]]:
        """Create travel time matrix"""
        from geopy.distance import geodesic
        
        locations = [(a.latitude, a.longitude) for a in activities]
        n = len(locations)
        matrix = [[0] * (n + 2) for _ in range(n + 2)]
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    dist = geodesic(locations[i], locations[j]).kilometers
                    # Assume walking, convert to minutes
                    time_min = int((dist / self.speeds["walking"]) * 60)
                    matrix[i][j] = time_min
        
        return matrix
    
    def _extract_solution(
        self,
        manager,
        routing,
        solution,
        activities: List[ActivityNode],
        day
    ) -> Dict:
        """Extract solution from OR-Tools"""
        index = routing.Start(0)
        schedule = []
        
        total_cost = 0
        total_time = 0
        
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            
            if 0 <= node_index < len(activities):
                activity = activities[node_index]
                
                schedule.append({
                    "id": f"slot_{activity.id}",
                    "activity_id": activity.id,
                    "name": activity.name,
                    "type": "activity",
                    "start_time": self._minutes_to_time(
                        solution.Min(routing.GetDimensionOrDie("Time").CumulVar(index))
                    ),
                    "duration": activity.duration,
                    "cost": activity.cost
                })
                
                total_cost += activity.cost
            
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            total_time += routing.GetArcCostForVehicle(previous_index, index, 0)
        
        return {
            "activities": schedule,
            "metrics": {
                "cost": total_cost,
                "time": total_time,
                "energy_used": sum(a.duration for a in activities) / 480  # 8 hours
            }
        }
    
    def _select_activities_for_day(
        self,
        activities: List[ActivityNode],
        day,
        constraints: Dict
    ) -> List[ActivityNode]:
        """Select activities appropriate for this day"""
        # Filter by energy level, preferences, etc.
        # This is simplified
        return activities[:5]  # Limit to 5 per day
    
    def _optimize_weighted(
        self,
        activities: List[ActivityNode],
        days: List,
        weights: Dict,
        constraints: Dict,
        fixed_activities: List[str]
    ) -> Optional[Dict]:
        """Optimize with specific weights"""
        # Implementation would adjust objective function
        result = self.solve_vrp(activities, days, constraints)
        
        # Calculate weighted score
        total_cost = sum(
            d["metrics"].get("cost", 0)
            for d in result["days"].values()
        )
        
        return {
            "cost": total_cost,
            "experience": 0,  # Would calculate
            "time": 0,
            "comfort": 0,
            "novelty": 0,
            "itinerary": result["days"]
        }
    
    def _generate_weight_sets(
        self,
        objectives: List[str],
        count: int
    ) -> List[Dict]:
        """Generate diverse weight combinations"""
        import itertools
        
        # Create diverse weight sets
        weights = []
        
        # Even distribution
        n = len(objectives)
        even = {obj: 1.0/n for obj in objectives}
        weights.append(even)
        
        # Prioritize each objective
        for obj in objectives:
            w = {o: 0.1 for o in objectives}
            w[obj] = 0.7
            weights.append(w)
        
        return weights[:count]
    
    def _filter_pareto(self, solutions: List) -> List:
        """Filter to non-dominated solutions"""
        if not solutions:
            return []
        
        pareto = []
        for i, sol in enumerate(solutions):
            dominated = False
            for j, other in enumerate(solutions):
                if i != j and self._dominates(other, sol):
                    dominated = True
                    break
            
            if not dominated:
                pareto.append(sol)
        
        # Assign ranks
        for i, sol in enumerate(pareto):
            sol.rank = i + 1
        
        return pareto
    
    def _dominates(self, sol1, sol2) -> bool:
        """Check if sol1 dominates sol2"""
        # Lower cost is better, higher experience is better
        cost_better = sol1.total_cost <= sol2.total_cost
        exp_better = sol1.total_experience_score >= sol2.total_experience_score
        
        return cost_better and exp_better and (
            sol1.total_cost < sol2.total_cost or
            sol1.total_experience_score > sol2.total_experience_score
        )
    
    def _minutes_to_time(self, minutes: int) -> str:
        """Convert minutes to HH:MM"""
        hours = minutes // 60
        mins = minutes % 60
        return f"{hours:02d}:{mins:02d}"