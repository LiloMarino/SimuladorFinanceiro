"""player daily stats

Revision ID: b5e9d3a7c218
Revises: c4f8a2d6b915
Create Date: 2026-12-11 10:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "b5e9d3a7c218"
down_revision: str | Sequence[str] | None = "c4f8a2d6b915"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def upgrade() -> None:
    _require_no_simulations(
        "A migration do estado diário da nota cria a tabela e não reconstrói as "
        "partidas gravadas: esvazie as partidas antes."
    )

    op.create_table(
        "player_daily_stats",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("periods", sa.Integer(), nullable=False),
        sa.Column("returns", sa.Integer(), nullable=False),
        sa.Column("quota", sa.Numeric(), nullable=False),
        sa.Column("peak", sa.Numeric(), nullable=False),
        sa.Column("max_drawdown", sa.Numeric(), nullable=False),
        sa.Column("underwater", sa.Integer(), nullable=False),
        sa.Column("longest_underwater", sa.Integer(), nullable=False),
        sa.Column("log_sum", sa.Numeric(), nullable=False),
        sa.Column("log_squares", sa.Numeric(), nullable=False),
        sa.Column("excess_sum", sa.Numeric(), nullable=False),
        sa.Column("downside_sum", sa.Numeric(), nullable=False),
        sa.Column("month", sa.Date(), nullable=True),
        sa.Column("month_value", sa.Numeric(), nullable=False),
        sa.Column("month_cdi", sa.Numeric(), nullable=False),
        sa.Column("worst_month", sa.Numeric(), nullable=True),
        sa.Column("months", sa.Integer(), nullable=False),
        sa.Column("months_above_cdi", sa.Integer(), nullable=False),
        sa.Column("positive_months", sa.Integer(), nullable=False),
        sa.Column("cdi_growth", sa.Numeric(), nullable=False),
        sa.Column("ibov_base", sa.Numeric(), nullable=True),
        sa.Column("ibov_level", sa.Numeric(), nullable=True),
        sa.Column("log_return", sa.Numeric(), nullable=True),
        sa.Column("drawdown", sa.Numeric(), nullable=True),
        sa.Column("score", sa.Numeric(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id", "day"],
            [
                "snapshots.simulation_id",
                "snapshots.player_id",
                "snapshots.snapshot_date",
            ],
            name="player_daily_stats_snapshot_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "simulation_id", "player_id", "day", name="player_daily_stats_pkey"
        ),
    )


def downgrade() -> None:
    _require_no_simulations(
        "A volta do estado diário da nota descarta a tabela e não a refaz nas "
        "partidas gravadas: esvazie as partidas antes."
    )

    op.drop_table("player_daily_stats")
