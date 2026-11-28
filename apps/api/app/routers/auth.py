from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.ldap_client import LdapAuthError, authenticate_ad
from app.models import Employee
from app.schemas import EmployeeOut, LoginBody, LoginOut
from app.security import create_token, get_current_employee, is_it_or_hr

router = APIRouter(prefix="/auth", tags=["auth"])


def to_out(emp: Employee, db: Session) -> EmployeeOut:
    reports = (
        db.query(Employee.id).filter(Employee.manager_username == emp.username).first() is not None
    )
    return EmployeeOut(
        id=emp.id,
        username=emp.username,
        display_name=emp.display_name,
        mail=emp.mail,
        description=emp.description,
        office=emp.office,
        manager_username=emp.manager_username,
        role=emp.role,
        is_it_or_hr=is_it_or_hr(emp),
        is_manager=reports or is_it_or_hr(emp),
    )


def upsert_from_ldap(db: Session, profile) -> Employee:
    emp = db.query(Employee).filter(Employee.username == profile.username).one_or_none()
    if emp is None:
        emp = Employee(username=profile.username, role="employee", active=True)
        db.add(emp)
    emp.display_name = profile.display_name
    emp.mail = profile.mail
    emp.description = profile.description
    emp.office = profile.office
    if profile.manager_username:
        emp.manager_username = profile.manager_username
    db.commit()
    db.refresh(emp)
    return emp


@router.post("/login", response_model=LoginOut)
def login(body: LoginBody, db: Session = Depends(get_db)):
    try:
        profile = authenticate_ad(body.username, body.password)
    except LdapAuthError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc)) from exc
    emp = upsert_from_ldap(db, profile)
    return LoginOut(token=create_token(emp), employee=to_out(emp, db))


@router.get("/me", response_model=EmployeeOut)
def me(emp: Employee = Depends(get_current_employee), db: Session = Depends(get_db)):
    return to_out(emp, db)
