from math import atan2, cos, radians, sin, sqrt


def haversine_meters(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371000
    p1, p2 = radians(lat1), radians(lat2)
    dphi = radians(lat2 - lat1)
    dlmb = radians(lng2 - lng1)
    a = sin(dphi / 2) ** 2 + cos(p1) * cos(p2) * sin(dlmb / 2) ** 2
    return 2 * r * atan2(sqrt(a), sqrt(1 - a))


def punch_status(distance_m: float, inner_m: float, outer_m: float) -> str:
    if distance_m <= inner_m:
        return "auto"
    if distance_m <= outer_m:
        return "pending"
    return "outside"
