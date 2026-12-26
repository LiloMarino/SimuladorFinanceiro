"""dinheiro dos investidores em grupos: o aplicado passa a ser um por grupo

Revision ID: c3a9f1d72b84
Revises: c4a9d1f7e2b6
Create Date: 2026-12-26 13:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c3a9f1d72b84"
down_revision: str | Sequence[str] | None = "c4a9d1f7e2b6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Cada coluna e a fração do aplicado que ela recebe: o público de renda e o de crescimento meio a
# meio, e o de renda dividido entre os grupos dele
USED_COLUMNS: tuple[tuple[str, str], ...] = (
    ("used_growth", "0.5"),
    ("used_income_any", "0.25"),
    ("used_income_stock", "0.125"),
    ("used_income_conservative", "0.125"),
)


def upgrade() -> None:
    for name, _ in USED_COLUMNS:
        op.add_column(
            "fund_investor_pools",
            sa.Column(name, sa.Numeric(precision=20, scale=6), nullable=True),
        )
    shares = ", ".join(f"{name} = used * {share}" for name, share in USED_COLUMNS)
    op.execute(f"UPDATE fund_investor_pools SET {shares}")
    for name, _ in USED_COLUMNS:
        op.alter_column("fund_investor_pools", name, nullable=False)
    op.drop_column("fund_investor_pools", "used")


def downgrade() -> None:
    op.add_column(
        "fund_investor_pools",
        sa.Column("used", sa.Numeric(precision=20, scale=6), nullable=True),
    )
    total = " + ".join(name for name, _ in USED_COLUMNS)
    op.execute(f"UPDATE fund_investor_pools SET used = {total}")
    op.alter_column("fund_investor_pools", "used", nullable=False)
    for name, _ in USED_COLUMNS:
        op.drop_column("fund_investor_pools", name)
