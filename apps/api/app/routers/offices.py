from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Employee, Office
from app.schemas import ManagerPatch, OfficePatch
from app.security import require_it_or_hr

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


@router.post("/offices")
def create_office(
    body: OfficeCreate,
    _: Employee = Depends(require_it_or_hr),
    db: Session = Depends(get_db),
):
    if body.inner_radius_meters >= body.outer_radius_meters:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "inner harus lebih kecil dari outer")
    existing = db.query(Office).filter(Office.name.ilike(body.name)).one_or_none()
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, "kantor sudah ada")
    office = Office(**body.model_dump())
    db.add(office)
    db.commit()
    db.refresh(office)
    return office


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
