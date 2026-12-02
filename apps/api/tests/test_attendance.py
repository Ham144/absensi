from app.models import Employee, Office
from tests.conftest import auth_header, jpeg_bytes


def _clock(client, db, username, lat, lng, punch_id, accuracy=10, is_mock=False, path="/attendance/clock-in"):
    files = {"photo": ("s.jpg", jpeg_bytes(), "image/jpeg")}
    data = {
        "lat": str(lat),
        "lng": str(lng),
        "accuracy": str(accuracy),
        "client_punch_id": punch_id,
        "is_mock": "true" if is_mock else "false",
    }
    return client.post(path, data=data, files=files, headers=auth_header(db, username))


def test_clock_in_inner_auto(client, db):
    res = _clock(client, db, "budi", -6.2, 106.8, "p1")
    assert res.status_code == 200, res.text
    assert res.json()["clock_in_status"] == "auto"


def test_clock_in_outer_pending(client, db):
    # ~111m north of HO
    res = _clock(client, db, "budi", -6.199, 106.8, "p2")
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["clock_in_status"] == "pending"
    assert body["clock_in_distance"] > 80


def test_outside_outer_rejected(client, db):
    res = _clock(client, db, "budi", -6.0, 106.8, "p3")
    assert res.status_code == 400


def test_mock_rejected(client, db):
    res = _clock(client, db, "budi", -6.2, 106.8, "p4", is_mock=True)
    assert res.status_code == 403


def test_accuracy_rejected(client, db):
    res = _clock(client, db, "budi", -6.2, 106.8, "p5", accuracy=80)
    assert res.status_code == 400


def test_idempotent_client_punch_id(client, db):
    a = _clock(client, db, "budi", -6.2, 106.8, "same")
    b = _clock(client, db, "budi", -6.2, 106.8, "same")
    assert a.status_code == 200
    assert b.status_code == 200
    assert a.json()["id"] == b.json()["id"]


def test_duplicate_different_id_conflict(client, db):
    assert _clock(client, db, "budi", -6.2, 106.8, "d1").status_code == 200
    assert _clock(client, db, "budi", -6.2, 106.8, "d2").status_code == 409


def test_manager_reviews_report_not_stranger(client, db):
    assert _clock(client, db, "budi", -6.199, 106.8, "rev").status_code == 200
    day_id = client.get("/attendance/pending", headers=auth_header(db, "sari")).json()[0]["id"]
    ok = client.post(
        f"/attendance/{day_id}/review",
        json={"direction": "in", "decision": "approved"},
        headers=auth_header(db, "sari"),
    )
    assert ok.status_code == 200
    assert ok.json()["clock_in_status"] == "approved"
    assert ok.json()["clock_in_reviewed_by"] == "sari"

    other = Employee(
        username="andi",
        display_name="Andi",
        description="SALES",
        office="HO",
        manager_username="nobody",
        role="employee",
    )
    db.add(other)
    db.commit()
    forbidden = client.post(
        f"/attendance/{day_id}/review",
        json={"direction": "in", "decision": "rejected"},
        headers=auth_header(db, "andi"),
    )
    assert forbidden.status_code == 403


def test_clock_at_other_branch(client, db):
    db.add(
        Office(
            name="SBY",
            latitude=-7.25,
            longitude=112.75,
            inner_radius_meters=80,
            outer_radius_meters=250,
        )
    )
    db.commit()
    res = _clock(client, db, "budi", -7.25, 112.75, "sby")
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["clock_in_status"] == "auto"
    assert body["clock_in_office"] == "SBY"


def test_clock_blocked_until_office_has_gps(client, db):
    db.query(Office).delete()
    db.add(Office(name="WL Pluit", inner_radius_meters=80, outer_radius_meters=250))
    db.commit()
    res = _clock(client, db, "budi", -6.2, 106.8, "nogps")
    assert res.status_code == 400
    assert "koordinat" in res.json()["detail"]


def test_import_stock_office_names(client, db, monkeypatch):
    monkeypatch.setattr(
        "app.routers.offices.list_stock_office_names",
        lambda: ["WL Pluit", "WL Bekasi"],
    )
    res = client.post("/offices/from-stock-opname", headers=auth_header(db, "ituser"))
    assert res.status_code == 200, res.text
    body = res.json()
    assert set(body["names"]) >= {"WL Pluit", "WL Bekasi"}
    assert "WL Pluit" in body["missing_gps"]


def test_import_offices_csv(client, db):
    res = client.post(
        "/offices/import",
        json={"csv": "name,lat,lng\nBDG,-6.91,107.6\n"},
        headers=auth_header(db, "ituser"),
    )
    assert res.status_code == 200, res.text
    assert "BDG" in res.json()["names"]
    listed = client.get("/offices", headers=auth_header(db, "ituser"))
    names = {row["name"] for row in listed.json()}
    assert {"HO", "BDG"} <= names


def test_clock_out_after_in(client, db):
    assert _clock(client, db, "budi", -6.2, 106.8, "in1").status_code == 200
    out = _clock(client, db, "budi", -6.2, 106.8, "out1", path="/attendance/clock-out")
    assert out.status_code == 200, out.text
    assert out.json()["clock_out_status"] == "auto"
    assert out.json()["clock_in_office"] == "HO"
    assert out.json()["clock_out_office"] == "HO"


def test_office_status_visible_to_staff(client, db):
    res = client.get("/offices/status", headers=auth_header(db, "budi"))
    assert res.status_code == 200
    assert res.json()["offices"] >= 1
    assert res.json()["offices_with_gps"] >= 1


def test_it_sees_roster(client, db):
    _clock(client, db, "budi", -6.2, 106.8, "it1")
    res = client.get("/attendance", headers=auth_header(db, "ituser"))
    assert res.status_code == 200
    assert len(res.json()) >= 1
    staff = client.get("/attendance", headers=auth_header(db, "budi"))
    assert staff.status_code == 403
