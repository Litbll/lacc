import math


def haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    radius = 6371000
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lng2 - lng1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius * c


def interpolate_points(lat1: float, lng1: float, lat2: float, lng2: float, steps: int) -> list[tuple[float, float]]:
    if steps <= 1:
        return [(lat2, lng2)]
    points = []
    for idx in range(1, steps + 1):
        ratio = idx / steps
        lat = lat1 + (lat2 - lat1) * ratio
        lng = lng1 + (lng2 - lng1) * ratio
        points.append((lat, lng))
    return points


def estimate_eta_minutes(distance_m: float, speed_mps: float = 12.0) -> int:
    if speed_mps <= 0:
        return 0
    seconds = distance_m / speed_mps
    return max(1, int(seconds / 60))
