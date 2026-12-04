"""add cashflow quantity

Revision ID: 9b4e7a1c5d20
Revises: 2d5ecc37603d
Create Date: 2026-12-04 12:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "9b4e7a1c5d20"
down_revision: str | Sequence[str] | None = "2d5ecc37603d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "event_cashflow",
        sa.Column("quantity", sa.Numeric(precision=20, scale=6), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("event_cashflow", "quantity")
