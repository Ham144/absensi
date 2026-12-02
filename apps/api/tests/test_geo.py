from types import SimpleNamespace

from app.geo import haversine_meters, punch_status, resolve_office
from app.seed import parse_office_csv


def test_inner_outer_outside():
    assert punch_status(10, 80, 250) == "auto"
    assert punch_status(80, 80, 250) == "auto"
    assert punch_status(120, 80, 250) == "pending"
    assert punch_status(250, 80, 250) == "pending"
    assert punch_status(251, 80, 250) == "outside"


def test_haversine_zero():
    assert haversine_meters(-6.2, 106.8, -6.2, 106.8) == 0


def _office(name, lat, lng, inner=80, outer=250):
    return SimpleNamespace(
        name=name,
        latitude=lat,
        longitude=lng,
        inner_radius_meters=inner,
        outer_radius_meters=outer,
    )


def test_resolve_nearest_of_many_offices():
    ho = _office("HO", -6.2, 106.8)
    sby = _office("SBY", -7.25, 112.75)
    picked = resolve_office([ho, sby], -7.25, 112.75, preferred_name="HO")
    assert picked is not None
    assert picked[2].name == "SBY"
    assert picked[1] == "auto"


def test_resolve_prefers_ad_office_when_inside():
    ho = _office("HO", -6.2, 106.8)
    annex = _office("ANNEX", -6.2002, 106.8)
    picked = resolve_office([ho, annex], -6.2, 106.8, preferred_name="HO")
    assert picked is not None
    assert picked[2].name == "HO"


def test_resolve_outside_all():
    ho = _office("HO", -6.2, 106.8)
    assert resolve_office([ho], 0, 0, preferred_name="HO") is None


def test_resolve_skips_offices_without_gps():
    unnamed = SimpleNamespace(
        name="WL Pluit",
        latitude=None,
        longitude=None,
        inner_radius_meters=80,
        outer_radius_meters=250,
    )
    ho = _office("HO", -6.2, 106.8)
    picked = resolve_office([unnamed, ho], -6.2, 106.8)
    assert picked is not None
    assert picked[2].name == "HO"


def test_parse_office_csv():
    rows = parse_office_csv("name,lat,lng\nHO,-6.2,106.8\nSBY,-7.25,112.75\n")
    assert [r["name"] for r in rows] == ["HO", "SBY"]
