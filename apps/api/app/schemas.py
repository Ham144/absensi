from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class LoginBody(BaseModel):
    username: str
    password: str


class EmployeeOut(BaseModel):
    id: int
    username: str
    display_name: str
    mail: str | None
    description: str
    office: str | None
    manager_username: str | None
    role: str
    is_it_or_hr: bool
    is_manager: bool

    model_config = ConfigDict(from_attributes=True)


class LoginOut(BaseModel):
    token: str
    employee: EmployeeOut


class PunchMeta(BaseModel):
    client_punch_id: str
    lat: float
    lng: float
    accuracy: float
    is_mock: bool = False
    device_captured_at: datetime | None = None


class ReviewBody(BaseModel):
    direction: str = Field(pattern="^(in|out)$")
    decision: str = Field(pattern="^(approved|rejected)$")


class OfficePatch(BaseModel):
    latitude: float | None = None
    longitude: float | None = None
    inner_radius_meters: float | None = None
    outer_radius_meters: float | None = None


class ManagerPatch(BaseModel):
    manager_username: str | None = None
    role: str | None = None


class AttendanceOut(BaseModel):
    id: int
    employee_id: int
    username: str | None = None
    display_name: str | None = None
    description: str | None = None
    office: str | None = None
    work_date: date
    clock_in_at: datetime | None
    clock_out_at: datetime | None
    clock_in_status: str | None
    clock_out_status: str | None
    clock_in_distance: float | None
    clock_out_distance: float | None
    clock_in_photo: str | None
    clock_out_photo: str | None
    clock_in_office: str | None = None
    clock_out_office: str | None = None
    clock_in_lat: float | None = None
    clock_in_lng: float | None = None
    clock_out_lat: float | None = None
    clock_out_lng: float | None = None
    clock_in_reviewed_by: str | None
    clock_out_reviewed_by: str | None
    clock_in_reviewed_at: datetime | None = None
    clock_out_reviewed_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
