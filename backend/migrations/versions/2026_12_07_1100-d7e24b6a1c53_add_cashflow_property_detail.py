"""add cashflow property detail

Revision ID: d7e24b6a1c53
Revises: c3a81f5d9e42
Create Date: 2026-12-07 11:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "d7e24b6a1c53"
down_revision: str | Sequence[str] | None = "c3a81f5d9e42"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "event_cashflow",
        sa.Column(
            "property_detail", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
    )


def downgrade() -> None:
    op.drop_column("event_cashflow", "property_detail")
