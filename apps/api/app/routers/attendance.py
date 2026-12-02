from datetime import date, datetime
from io import StringIO
import csv

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload

from app.db import get_db
from app.models import AttendanceDay, Employee
from app.punch import clock, serialize_day
from app.schemas import ReviewBody
from app.security import get_current_employee, is_it_or_hr, require_it_or_hr

router = APIRouter(prefix="/attendance", tags=["attendance"])


def _parse_dt(raw: str | None) -> datetime | None:
    if not raw:
        return None
    return datetime.fromisoformat(raw.replace("Z", "+00:00"))


@router.post("/clock-in")
def clock_in(
    lat: float = Form(...),
    lng: float = Form(...),
    accuracy: float = Form(...),
    client_punch_id: str = Form(...),
    is_mock: bool = Form(False),
    device_captured_at: str | None = Form(None),
    photo: UploadFile = File(...),
    emp: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db),
):
    day = clock(
        db,
        emp,
        "in",
        lat=lat,
        lng=lng,
        accuracy=accuracy,
        is_mock=is_mock,
        client_punch_id=client_punch_id,
        device_captured_at=_parse_dt(device_captured_at),
        photo=photo,
    )
    return serialize_day(day, emp)


@router.post("/clock-out")
def clock_out(
    lat: float = Form(...),
    lng: float = Form(...),
    accuracy: float = Form(...),
    client_punch_id: str = Form(...),
    is_mock: bool = Form(False),
    device_captured_at: str | None = Form(None),
    photo: UploadFile = File(...),
    emp: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db),
):
    day = clock(
        db,
        emp,
        "out",
        lat=lat,
        lng=lng,
        accuracy=accuracy,
        is_mock=is_mock,
        client_punch_id=client_punch_id,
        device_captured_at=_parse_dt(device_captured_at),
        photo=photo,
    )
    return serialize_day(day, emp)


@router.get("/me")
def my_attendance(
    emp: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(AttendanceDay)
        .filter(AttendanceDay.employee_id == emp.id)
        .order_by(AttendanceDay.work_date.desc())
        .limit(60)
        .all()
    )
    return [serialize_day(r, emp) for r in rows]


def _pending_filter(db: Session, viewer: Employee):
    q = db.query(AttendanceDay).join(Employee).options(joinedload(AttendanceDay.employee))
    pending = (
        (AttendanceDay.clock_in_status == "pending")
        | (AttendanceDay.clock_out_status == "pending")
    )
    q = q.filter(pending)
    if not is_it_or_hr(viewer):
        q = q.filter(Employee.manager_username == viewer.username)
    return q


@router.get("/pending")
def pending(
    emp: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db),
):
    rows = _pending_filter(db, emp).order_by(AttendanceDay.work_date.desc()).limit(200).all()
    return [serialize_day(r) for r in rows]


@router.get("/pending/count")
def pending_count(
    emp: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db),
):
    return {"count": _pending_filter(db, emp).count()}


@router.post("/{attendance_id}/review")
def review(
    attendance_id: int,
    body: ReviewBody,
    emp: Employee = Depends(get_current_employee),
    db: Session = Depends(get_db),
):
    day = (
        db.query(AttendanceDay)
        .options(joinedload(AttendanceDay.employee))
        .filter(AttendanceDay.id == attendance_id)
        .one_or_none()
    )
    if day is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "tidak ditemukan")
    owner = day.employee
    allowed = is_it_or_hr(emp) or owner.manager_username == emp.username
    if not allowed:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "bukan atasan pegawai ini")

    now = datetime.now(day.clock_in_at.tzinfo) if day.clock_in_at else datetime.utcnow()
    if body.direction == "in":
        if day.clock_in_status != "pending":
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "clock in tidak pending")
        day.clock_in_status = body.decision
        day.clock_in_reviewed_by = emp.username
        day.clock_in_reviewed_at = now
    else:
        if day.clock_out_status != "pending":
            raise HTTPException(status.HTTP_400_BAD_REQUEST, "clock out tidak pending")
        day.clock_out_status = body.decision
        day.clock_out_reviewed_by = emp.username
        day.clock_out_reviewed_at = now
    db.commit()
    db.refresh(day)
    return serialize_day(day)


@router.get("")
def roster(
    work_date: date | None = Query(None),
    description: str | None = None,
    office: str | None = None,
    emp: Employee = Depends(require_it_or_hr),
    db: Session = Depends(get_db),
):
    q = db.query(AttendanceDay).join(Employee).options(joinedload(AttendanceDay.employee))
    if work_date:
        q = q.filter(AttendanceDay.work_date == work_date)
    if description:
        q = q.filter(Employee.description == description)
    if office:
        q = q.filter(Employee.office.ilike(office))
    rows = q.order_by(Employee.display_name.asc()).limit(500).all()
    return [serialize_day(r) for r in rows]


@router.get("/export")
def export_csv(
    work_date: date = Query(..., alias="date"),
    emp: Employee = Depends(require_it_or_hr),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(AttendanceDay)
        .join(Employee)
        .options(joinedload(AttendanceDay.employee))
        .filter(AttendanceDay.work_date == work_date)
        .all()
    )
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "username",
            "display_name",
            "description",
            "office",
            "date",
            "clock_in",
            "clock_out",
            "clock_in_status",
            "clock_out_status",
            "clock_in_office",
            "clock_out_office",
            "in_lat",
            "in_lng",
            "out_lat",
            "out_lng",
            "in_reviewed_by",
            "out_reviewed_by",
        ]
    )
    for r in rows:
        e = r.employee
        writer.writerow(
            [
                e.username,
                e.display_name,
                e.description,
                e.office,
                r.work_date.isoformat(),
                r.clock_in_at.isoformat() if r.clock_in_at else "",
                r.clock_out_at.isoformat() if r.clock_out_at else "",
                r.clock_in_status or "",
                r.clock_out_status or "",
                r.clock_in_office or "",
                r.clock_out_office or "",
                r.clock_in_lat or "",
                r.clock_in_lng or "",
                r.clock_out_lat or "",
                r.clock_out_lng or "",
                r.clock_in_reviewed_by or "",
                r.clock_out_reviewed_by or "",
            ]
        )
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=absensi-{work_date}.csv"},
    )
