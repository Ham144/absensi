from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import Employee

bearer = HTTPBearer(auto_error=False)


def create_token(employee: Employee) -> str:
    exp = datetime.now(timezone.utc) + timedelta(hours=settings.jwt_expire_hours)
    payload = {
        "sub": employee.username,
        "uid": employee.id,
        "role": employee.role,
        "description": employee.description,
        "exp": exp,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def get_current_employee(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> Employee:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "token wajib")
    try:
        payload = jwt.decode(creds.credentials, settings.jwt_secret, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "token tidak valid") from exc
    username = payload.get("sub")
    emp = db.query(Employee).filter(Employee.username == username, Employee.active.is_(True)).one_or_none()
    if emp is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "user tidak aktif")
    return emp


def is_it_or_hr(emp: Employee) -> bool:
    return emp.description == "IT" or emp.role == "hr"


def require_it_or_hr(emp: Employee = Depends(get_current_employee)) -> Employee:
    if not is_it_or_hr(emp):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "hanya IT/HR")
    return emp
