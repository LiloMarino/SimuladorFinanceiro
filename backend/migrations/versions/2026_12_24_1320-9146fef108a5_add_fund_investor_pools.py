"""dinheiro dos investidores nas gestoras

Revision ID: 9146fef108a5
Revises: 5b1e7c2d9a04
Create Date: 2026-12-24 13:20:47.629051
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "9146fef108a5"
down_revision: str | Sequence[str] | None = "5b1e7c2d9a04"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "fund_investor_pools",
        sa.Column(
            "simulation_id", sa.BigInteger(), autoincrement=False, nullable=False
        ),
        sa.Column("total", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("used", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("returned", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("counted", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="fund_investor_pools_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("simulation_id", name="fund_investor_pools_pkey"),
    )
    # As partidas que já existem seguem com o formador de mercado sem limite: a regra ausente
    # assume o padrão, ligada, que vale para as partidas novas
    op.execute(
        "UPDATE simulations SET rules = rules"
        " || jsonb_build_object('fund_investor_pool_enabled', false)"
    )


def downgrade() -> None:
    op.execute("UPDATE simulations SET rules = rules - 'fund_investor_pool_enabled'")
    op.drop_table("fund_investor_pools")
