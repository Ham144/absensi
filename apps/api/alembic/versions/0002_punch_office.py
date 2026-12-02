"""record which office a punch used

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-30

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: Union[str, Sequence[str], None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("absensi_attendance_days", sa.Column("clock_in_office", sa.String(length=128), nullable=True))
    op.add_column("absensi_attendance_days", sa.Column("clock_out_office", sa.String(length=128), nullable=True))


def downgrade() -> None:
    op.drop_column("absensi_attendance_days", "clock_out_office")
    op.drop_column("absensi_attendance_days", "clock_in_office")
