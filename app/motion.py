from math import isfinite


MAX_SPEED = 0.1
SAFE_DISTANCE = 0.25
GOAL_TOLERANCE = 0.02


def motion_speed(
    remaining: float,
    obstacle_distance: float,
) -> float:
    if not isfinite(remaining) or not isfinite(obstacle_distance):
        raise ValueError("Distance must be finite")

    if remaining < 0 or obstacle_distance < 0:
        raise ValueError("Distance cannot be negative")

    if remaining <= GOAL_TOLERANCE:
        return 0.0

    if obstacle_distance <= SAFE_DISTANCE:
        return 0.0

    return min(MAX_SPEED, remaining)
