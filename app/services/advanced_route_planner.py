from __future__ import annotations

import math
from typing import Any

from pydantic import BaseModel


class RouteContext(BaseModel):
    """
    Context for route planning, containing all necessary information
    to determine the optimal path and parameters.
    """
    start_lat: float
    start_lng: float
    end_lat: float
    end_lng: float
    drone_battery_pct: int
    drone_capacity_kg: float
    drone_speed_mps: float
    cargo_weight_kg: float
    cold_chain_type: str | None = None  # "cold", "frozen", "standard"
    priority: str | None = None  # "time", "energy", "safety"


def calculate_advanced_route(context: RouteContext) -> dict[str, Any]:
    """
    Calculate route adjustment parameters based on complex factors.
    Returns a dictionary with:
    - speed_mps: Recommended speed
    - step_distance_m: Interpolation step size
    - note: Explanation of the logic
    - risk_level: Estimated risk (0-1)
    - energy_consumption_per_km: Estimated percentage
    """
    
    # 1. Base params
    base_speed = context.drone_speed_mps or 12.0
    distance_m = _haversine_m(
        context.start_lat, context.start_lng, context.end_lat, context.end_lng
    )
    
    # 2. Weight Factor
    # Heavier cargo -> slower speed to save battery and ensure stability
    load_ratio = 0.0
    if context.drone_capacity_kg > 0:
        load_ratio = context.cargo_weight_kg / context.drone_capacity_kg
    
    speed_penalty = 0.0
    if load_ratio > 0.8:
        speed_penalty += 2.0  # Slow down if near capacity
    elif load_ratio > 0.5:
        speed_penalty += 1.0

    # 3. Cold Chain Factor
    # frozen/cold needs faster delivery to ensure quality, but not too fast to drain battery
    if context.cold_chain_type in ("frozen", "cold"):
        # Boost speed slightly if battery permits
        if context.drone_battery_pct > 40:
            base_speed += 2.0
        else:
            # Low battery + cold chain = critical status
            pass

    # 4. Priority Factor
    if context.priority == "urgent":
        base_speed += 3.0
    elif context.priority == "energy":
        base_speed = max(8.0, base_speed - 2.0)  # Fly slower for efficiency

    # 5. Battery/Range Check
    # Estimate energy consumption
    # Conceptual formula: (load_factor * 1.5 + speed_factor * 1.2) * distance
    estimated_speed = max(5.0, base_speed - speed_penalty)
    
    # 6. Adjust step distance for path granularity
    # Shorter steps for complex/heavy flights to allow more frequent checkpoints
    step_distance = 800.0
    if load_ratio > 0.7 or context.priority == "safety":
        step_distance = 400.0
    
    return {
        "speed_mps": round(estimated_speed, 1),
        "step_distance_m": step_distance,
        "note": f"Advanced Algorithm: Load={load_ratio:.2f}, Priority={context.priority or 'Normal'}",
        "estimated_distance_m": distance_m
    }


def _haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c
