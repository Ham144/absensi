from io import BytesIO
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import get_db
from app.main import app
from app.models import Base, Employee, Office
from app.security import create_token


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "selfies"))
    from app.config import settings

    settings.upload_dir = str(tmp_path / "selfies")
    settings.gps_accuracy_max_meters = 50
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    office = Office(
        name="HO",
        latitude=-6.2,
        longitude=106.8,
        inner_radius_meters=80,
        outer_radius_meters=250,
    )
    emp = Employee(
        username="budi",
        display_name="Budi",
        description="SALES",
        office="HO",
        manager_username="sari",
        role="employee",
    )
    mgr = Employee(
        username="sari",
        display_name="Sari",
        description="SALES",
        office="HO",
        role="employee",
    )
    it = Employee(
        username="ituser",
        display_name="IT",
        description="IT",
        office="HO",
        role="employee",
    )
    session.add_all([office, emp, mgr, it])
    session.commit()
    yield session
    session.close()


@pytest.fixture
def client(db):
    def override():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def auth_header(db, username: str) -> dict:
    emp = db.query(Employee).filter(Employee.username == username).one()
    return {"Authorization": f"Bearer {create_token(emp)}"}


def jpeg_bytes() -> BytesIO:
    # minimal jpeg header is enough for storage; content-type set by client
    data = Path(__file__).with_name("tiny.jpg")
    if data.exists():
        return BytesIO(data.read_bytes())
    return BytesIO(b"\xff\xd8\xff\xd9")
