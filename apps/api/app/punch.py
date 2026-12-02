from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.config import settings
from app.geo import resolve_office
from app.models import AttendanceDay, Employee, Office
from app.storage import save_selfie


def work_date_now() -> datetime:
    return datetime.now(ZoneInfo(settings.timezone))


def serialize_day(day: AttendanceDay, emp: Employee | None = None) -> dict:
    person = emp or day.employee
    return {
        "id": day.id,
        "employee_id": day.employee_id,
        "username": person.username if person else None,
        "display_name": person.display_name if person else None,
        "description": person.description if person else None,
        "office": person.office if person else None,
        "work_date": day.work_date,
        "clock_in_at": day.clock_in_at,
        "clock_out_at": day.clock_out_at,
        "clock_in_status": day.clock_in_status,
        "clock_out_status": day.clock_out_status,
        "clock_in_distance": day.clock_in_distance,
        "clock_out_distance": day.clock_out_distance,
        "clock_in_photo": day.clock_in_photo,
        "clock_out_photo": day.clock_out_photo,
        "clock_in_office": day.clock_in_office,
        "clock_out_office": day.clock_out_office,
        "clock_in_lat": day.clock_in_lat,
        "clock_in_lng": day.clock_in_lng,
        "clock_out_lat": day.clock_out_lat,
        "clock_out_lng": day.clock_out_lng,
        "clock_in_reviewed_by": day.clock_in_reviewed_by,
        "clock_out_reviewed_by": day.clock_out_reviewed_by,
        "clock_in_reviewed_at": day.clock_in_reviewed_at,
        "clock_out_reviewed_at": day.clock_out_reviewed_at,
    }


def _office_for(db: Session, emp: Employee, lat: float, lng: float) -> tuple[Office, float, str]:
    offices = db.query(Office).all()
    if not offices:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "belum ada kantor dikonfigurasi, hubungi IT/HR",
        )
    if all(o.latitude is None or o.longitude is None for o in offices):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "IT/HR belum mengisi koordinat GPS kantor",
        )
    picked = resolve_office(offices, lat, lng, emp.office)
    if picked is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "di luar radius luar semua kantor")
    distance, zone, office = picked
    return office, distance, zone


def clock(
    db: Session,
    emp: Employee,
    direction: str,
    *,
    lat: float,
    lng: float,
    accuracy: float,
    is_mock: bool,
    client_punch_id: str,
    device_captured_at: datetime | None,
    photo: UploadFile,
) -> AttendanceDay:
    if is_mock:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "mock location ditolak")
    if accuracy > settings.gps_accuracy_max_meters:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"akurasi GPS {accuracy:.0f}m terlalu kasar (maks {settings.gps_accuracy_max_meters:.0f}m)",
        )

    office, distance, zone = _office_for(db, emp, lat, lng)

    now = work_date_now()
    day = (
        db.query(AttendanceDay)
        .filter(AttendanceDay.employee_id == emp.id, AttendanceDay.work_date == now.date())
        .one_or_none()
    )
    if day is None:
        day = AttendanceDay(employee_id=emp.id, work_date=now.date())
        db.add(day)
        db.flush()

    existing_id = day.clock_in_client_punch_id if direction == "in" else day.clock_out_client_punch_id
    existing_at = day.clock_in_at if direction == "in" else day.clock_out_at
    if existing_id == client_punch_id and existing_at is not None:
        return day
    if existing_at is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, f"sudah clock {direction} hari ini")
    if direction == "out" and day.clock_in_at is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "clock in dulu")

    filename = save_selfie(photo, emp.username, direction)
    if direction == "in":
        day.clock_in_at = now
        day.clock_in_device_at = device_captured_at
        day.clock_in_lat = lat
        day.clock_in_lng = lng
        day.clock_in_accuracy = accuracy
        day.clock_in_distance = distance
        day.clock_in_photo = filename
        day.clock_in_office = office.name
        day.clock_in_status = zone
        day.clock_in_client_punch_id = client_punch_id
    else:
        day.clock_out_at = now
        day.clock_out_device_at = device_captured_at
        day.clock_out_lat = lat
        day.clock_out_lng = lng
        day.clock_out_accuracy = accuracy
        day.clock_out_distance = distance
        day.clock_out_photo = filename
        day.clock_out_office = office.name
        day.clock_out_status = zone
        day.clock_out_client_punch_id = client_punch_id

    db.commit()
    db.refresh(day)
    return day
