from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Employee, Office
from app.schemas import ManagerPatch, OfficePatch
from app.seed import ensure_office_name, parse_office_csv, upsert_office
from app.security import get_current_employee, require_it_or_hr
from app.stock_offices import list_stock_office_names

router = APIRouter(tags=["admin"])


class OfficeCreate(BaseModel):
    name: str
    latitude: float
    longitude: float
    inner_radius_meters: float = 80
    outer_radius_meters: float = 250


@router.get("/offices")
def list_offices(_: Employee = Depends(require_it_or_hr), db: Session = Depends(get_db)):
    return db.query(Office).order_by(Office.name).all()


@router.get("/offices/status")
def office_status(_: Employee = Depends(get_current_employee), db: Session = Depends(get_db)):
    rows = db.query(Office).all()
    with_gps = sum(1 for o in rows if o.latitude is not None and o.longitude is not None)
    return {"offices": len(rows), "offices_with_gps": with_gps}


@router.post("/offices")
def create_office(
    body: OfficeCreate,
    _: Employee = Depends(require_it_or_hr),
    db: Session = Depends(get_db),
):
    if body.inner_radius_meters >= body.outer_radius_meters:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "inner harus lebih kecil dari outer")
    try:
        office = upsert_office(
            db,
            body.name,
            body.latitude,
            body.longitude,
            body.inner_radius_meters,
            body.outer_radius_meters,
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    db.commit()
    db.refresh(office)
    return office


class OfficeCsvBody(BaseModel):
    csv: str


@router.post("/offices/import")
def import_offices(
    body: OfficeCsvBody,
    _: Employee = Depends(require_it_or_hr),
    db: Session = Depends(get_db),
):
    try:
        rows = parse_office_csv(body.csv)
        offices = [
            upsert_office(
                db,
                row["name"],
                row["latitude"],
                row["longitude"],
                row["inner_radius_meters"],
                row["outer_radius_meters"],
            )
            for row in rows
        ]
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    db.commit()
    return {"count": len(offices), "names": [o.name for o in offices]}


@router.post("/offices/from-stock-opname")
def import_stock_office_names(
    _: Employee = Depends(require_it_or_hr),
    db: Session = Depends(get_db),
):
    try:
        names = list_stock_office_names()
    except Exception as exc:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            f"gagal baca stock_opname: {exc}",
        ) from exc
    if not names:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "OfficeMapping kosong")
    offices = [ensure_office_name(db, name) for name in names]
    db.commit()
    missing_gps = [o.name for o in offices if o.latitude is None or o.longitude is None]
    return {"count": len(offices), "names": [o.name for o in offices], "missing_gps": missing_gps}


@router.patch("/offices/{office_id}")
def patch_office(
    office_id: int,
    body: OfficePatch,
    _: Employee = Depends(require_it_or_hr),
    db: Session = Depends(get_db),
):
    office = db.query(Office).filter(Office.id == office_id).one_or_none()
    if office is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "kantor tidak ada")
    data = body.model_dump(exclude_unset=True)
    inner = data.get("inner_radius_meters", office.inner_radius_meters)
    outer = data.get("outer_radius_meters", office.outer_radius_meters)
    if inner >= outer:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "inner harus lebih kecil dari outer")
    for key, value in data.items():
        setattr(office, key, value)
    db.commit()
    db.refresh(office)
    return office


@router.get("/employees")
def list_employees(_: Employee = Depends(require_it_or_hr), db: Session = Depends(get_db)):
    return db.query(Employee).order_by(Employee.display_name).all()


@router.patch("/employees/{employee_id}")
def patch_employee(
    employee_id: int,
    body: ManagerPatch,
    _: Employee = Depends(require_it_or_hr),
    db: Session = Depends(get_db),
):
    emp = db.query(Employee).filter(Employee.id == employee_id).one_or_none()
    if emp is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "pegawai tidak ada")
    if body.manager_username is not None:
        emp.manager_username = body.manager_username.lower() or None
    if body.role is not None:
        if body.role not in {"employee", "hr"}:
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "role employee atau hr")
        emp.role = body.role
    db.commit()
    db.refresh(emp)
    return emp
