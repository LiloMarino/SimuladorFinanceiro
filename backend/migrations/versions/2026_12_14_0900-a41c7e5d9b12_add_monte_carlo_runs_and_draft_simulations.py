"""add monte carlo runs and draft simulations

Revision ID: a41c7e5d9b12
Revises: 0d2d3bb9cf29
Create Date: 2026-12-14 09:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "a41c7e5d9b12"
down_revision: str | Sequence[str] | None = "0d2d3bb9cf29"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "simulations",
        sa.Column(
            "is_draft", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
    )
    op.create_table(
        "monte_carlo_runs",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("years", sa.Integer(), nullable=False),
        sa.Column("price_impact", sa.Text(), nullable=False),
        sa.Column("starting_cash", sa.Numeric(precision=18, scale=2), nullable=False),
        sa.Column(
            "monthly_contribution", sa.Numeric(precision=18, scale=2), nullable=False
        ),
        sa.Column("seed_start", sa.BigInteger(), nullable=False),
        sa.Column("future_count", sa.Integer(), nullable=False),
        sa.Column(
            "participants", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("summary", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.PrimaryKeyConstraint("id", name="monte_carlo_runs_pkey"),
    )


def downgrade() -> None:
    op.drop_table("monte_carlo_runs")
    op.drop_column("simulations", "is_draft")
