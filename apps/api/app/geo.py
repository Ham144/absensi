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


def resolve_office(
    offices: list,
    lat: float,
    lng: float,
    preferred_name: str | None = None,
):
    """Pick the office this GPS falls into.

    Prefer the employee's AD office if they are inside that site's outer radius.
    Otherwise the nearest site whose outer radius covers the point.
    """
    scored = []
    for office in offices:
        if office.latitude is None or office.longitude is None:
            continue
        distance = haversine_meters(lat, lng, office.latitude, office.longitude)
        zone = punch_status(distance, office.inner_radius_meters, office.outer_radius_meters)
        scored.append((distance, zone, office))
    inside = [row for row in scored if row[1] != "outside"]
    if not inside:
        return None
    if preferred_name:
        home = [row for row in inside if row[2].name.lower() == preferred_name.strip().lower()]
        if home:
            return min(home, key=lambda row: row[0])
    return min(inside, key=lambda row: row[0])
