"""add chart drawings

Revision ID: 2d5ecc37603d
Revises: c3d8a5e91f47
Create Date: 2026-12-04 02:46:38.887171
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "2d5ecc37603d"
down_revision: str | Sequence[str] | None = "c3d8a5e91f47"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "chart_drawings",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("ticker", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("points", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("text", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="chart_drawings_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="chart_drawings_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="chart_drawings_pkey"),
    )
    op.create_index(
        "chart_drawings_player_ticker_idx",
        "chart_drawings",
        ["simulation_id", "user_id", "ticker"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("chart_drawings_player_ticker_idx", table_name="chart_drawings")
    op.drop_table("chart_drawings")
