"""allow offices without GPS until IT fills coordinates

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-30

"""

from typing import Sequence, Union

from alembic import op

revision: str = "0003"
down_revision: Union[str, Sequence[str], None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("absensi_offices", "latitude", nullable=True)
    op.alter_column("absensi_offices", "longitude", nullable=True)


def downgrade() -> None:
    op.alter_column("absensi_offices", "latitude", nullable=False)
    op.alter_column("absensi_offices", "longitude", nullable=False)
