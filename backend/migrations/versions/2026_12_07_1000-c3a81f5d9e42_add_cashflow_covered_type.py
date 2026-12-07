"""add cashflow covered type

Revision ID: c3a81f5d9e42
Revises: 4ba351833e8d
Create Date: 2026-12-07 10:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c3a81f5d9e42"
down_revision: str | Sequence[str] | None = "4ba351833e8d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "event_cashflow",
        sa.Column("covered_type", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("event_cashflow", "covered_type")
