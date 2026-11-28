from app.geo import haversine_meters, punch_status


def test_inner_outer_outside():
    assert punch_status(10, 80, 250) == "auto"
    assert punch_status(80, 80, 250) == "auto"
    assert punch_status(120, 80, 250) == "pending"
    assert punch_status(250, 80, 250) == "pending"
    assert punch_status(251, 80, 250) == "outside"


def test_haversine_zero():
    assert haversine_meters(-6.2, 106.8, -6.2, 106.8) == 0
