"""a parte da emissão de debêntures da empresa de jogador que os investidores de fora compraram

Revision ID: f3c8a1d6b9e2
Revises: e7b4d2f90a63
Create Date: 2026-12-27 21:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "f3c8a1d6b9e2"
down_revision: str | Sequence[str] | None = "e7b4d2f90a63"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "debentures",
        sa.Column(
            "investor_sales",
            postgresql.JSONB(),
            nullable=True,
        ),
    )


def downgrade() -> None:
    op.drop_column("debentures", "investor_sales")
