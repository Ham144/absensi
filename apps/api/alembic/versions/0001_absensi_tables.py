"""absensi tables

Revision ID: 0001
Revises:
Create Date: 2026-11-28

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "absensi_employees",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("username", sa.String(length=128), nullable=False),
        sa.Column("display_name", sa.String(length=255), nullable=False, server_default=""),
        sa.Column("mail", sa.String(length=255), nullable=True),
        sa.Column("description", sa.String(length=255), nullable=False),
        sa.Column("office", sa.String(length=128), nullable=True),
        sa.Column("manager_username", sa.String(length=128), nullable=True),
        sa.Column("role", sa.String(length=32), nullable=False, server_default="employee"),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("username"),
    )
    op.create_index("ix_absensi_employees_office", "absensi_employees", ["office"])
    op.create_index("ix_absensi_employees_manager", "absensi_employees", ["manager_username"])

    op.create_table(
        "absensi_offices",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column("inner_radius_meters", sa.Float(), nullable=False, server_default="80"),
        sa.Column("outer_radius_meters", sa.Float(), nullable=False, server_default="250"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "absensi_attendance_days",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("employee_id", sa.Integer(), nullable=False),
        sa.Column("work_date", sa.Date(), nullable=False),
        sa.Column("clock_in_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("clock_out_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("clock_in_device_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("clock_out_device_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("clock_in_lat", sa.Float(), nullable=True),
        sa.Column("clock_in_lng", sa.Float(), nullable=True),
        sa.Column("clock_in_accuracy", sa.Float(), nullable=True),
        sa.Column("clock_in_distance", sa.Float(), nullable=True),
        sa.Column("clock_in_photo", sa.String(length=512), nullable=True),
        sa.Column("clock_in_status", sa.String(length=32), nullable=True),
        sa.Column("clock_in_client_punch_id", sa.String(length=64), nullable=True),
        sa.Column("clock_in_reviewed_by", sa.String(length=128), nullable=True),
        sa.Column("clock_in_reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("clock_out_lat", sa.Float(), nullable=True),
        sa.Column("clock_out_lng", sa.Float(), nullable=True),
        sa.Column("clock_out_accuracy", sa.Float(), nullable=True),
        sa.Column("clock_out_distance", sa.Float(), nullable=True),
        sa.Column("clock_out_photo", sa.String(length=512), nullable=True),
        sa.Column("clock_out_status", sa.String(length=32), nullable=True),
        sa.Column("clock_out_client_punch_id", sa.String(length=64), nullable=True),
        sa.Column("clock_out_reviewed_by", sa.String(length=128), nullable=True),
        sa.Column("clock_out_reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["employee_id"], ["absensi_employees.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("employee_id", "work_date", name="uq_absensi_employee_day"),
        sa.UniqueConstraint("clock_in_client_punch_id"),
        sa.UniqueConstraint("clock_out_client_punch_id"),
    )
    op.create_index("ix_absensi_attendance_work_date", "absensi_attendance_days", ["work_date"])


def downgrade() -> None:
    op.drop_table("absensi_attendance_days")
    op.drop_table("absensi_offices")
    op.drop_table("absensi_employees")
