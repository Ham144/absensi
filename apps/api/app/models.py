from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Employee(Base):
    __tablename__ = "absensi_employees"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(255), default="")
    mail: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str] = mapped_column(String(255))
    office: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    manager_username: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    role: Mapped[str] = mapped_column(String(32), default="employee")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    attendance_days: Mapped[list["AttendanceDay"]] = relationship(back_populates="employee")


class Office(Base):
    __tablename__ = "absensi_offices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    inner_radius_meters: Mapped[float] = mapped_column(Float, default=80)
    outer_radius_meters: Mapped[float] = mapped_column(Float, default=250)


class AttendanceDay(Base):
    __tablename__ = "absensi_attendance_days"
    __table_args__ = (UniqueConstraint("employee_id", "work_date", name="uq_absensi_employee_day"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("absensi_employees.id"), index=True)
    work_date: Mapped[date] = mapped_column(Date, index=True)

    clock_in_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    clock_out_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    clock_in_device_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    clock_out_device_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    clock_in_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    clock_in_lng: Mapped[float | None] = mapped_column(Float, nullable=True)
    clock_in_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    clock_in_distance: Mapped[float | None] = mapped_column(Float, nullable=True)
    clock_in_photo: Mapped[str | None] = mapped_column(String(512), nullable=True)
    clock_in_office: Mapped[str | None] = mapped_column(String(128), nullable=True)
    clock_in_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    clock_in_client_punch_id: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    clock_in_reviewed_by: Mapped[str | None] = mapped_column(String(128), nullable=True)
    clock_in_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    clock_out_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    clock_out_lng: Mapped[float | None] = mapped_column(Float, nullable=True)
    clock_out_accuracy: Mapped[float | None] = mapped_column(Float, nullable=True)
    clock_out_distance: Mapped[float | None] = mapped_column(Float, nullable=True)
    clock_out_photo: Mapped[str | None] = mapped_column(String(512), nullable=True)
    clock_out_office: Mapped[str | None] = mapped_column(String(128), nullable=True)
    clock_out_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    clock_out_client_punch_id: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    clock_out_reviewed_by: Mapped[str | None] = mapped_column(String(128), nullable=True)
    clock_out_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    employee: Mapped[Employee] = relationship(back_populates="attendance_days")
