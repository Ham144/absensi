from app.ldap_client import LdapProfile
from app.models import Employee


def test_login_persists_employee(client, db, monkeypatch):
    profile = LdapProfile(
        username="joko",
        display_name="Joko",
        mail="joko@csi.local",
        description="IT",
        office="HO",
        manager_username="sari",
    )

    def fake_ad(username: str, password: str) -> LdapProfile:
        assert "joko" in username.lower()
        assert password == "secret"
        return profile

    monkeypatch.setattr("app.routers.auth.authenticate_ad", fake_ad)
    res = client.post("/auth/login", json={"username": r"CSI\Joko", "password": "secret"})
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["token"]
    assert body["employee"]["username"] == "joko"
    assert body["employee"]["is_it_or_hr"] is True
    row = db.query(Employee).filter(Employee.username == "joko").one()
    assert row.display_name == "Joko"
    assert row.office == "HO"
    assert row.manager_username == "sari"

    profile.display_name = "Joko Updated"
    second = client.post("/auth/login", json={"username": "joko", "password": "secret"})
    assert second.status_code == 200
    db.refresh(row)
    assert row.display_name == "Joko Updated"
    assert db.query(Employee).filter(Employee.username == "joko").count() == 1
