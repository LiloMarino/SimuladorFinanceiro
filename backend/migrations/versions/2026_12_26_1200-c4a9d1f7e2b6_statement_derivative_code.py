"""código da opção e do contrato futuro no extrato de caixa

Revision ID: c4a9d1f7e2b6
Revises: b7d2e4a91c05
Create Date: 2026-12-26 12:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c4a9d1f7e2b6"
down_revision: str | Sequence[str] | None = "b7d2e4a91c05"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

CODE_CHECK = "event_cashflow_derivative_code_by_type_check"
DERIVATIVE_EVENTS: tuple[str, ...] = (
    "OPTION_BUY",
    "OPTION_SELL",
    "OPTION_BUY_FORCED",
    "OPTION_EXPIRY_RECEIVED",
    "OPTION_EXPIRY_PAID",
    "DERIVATIVE_GUARANTEE_LOCK",
    "DERIVATIVE_GUARANTEE_RELEASE",
    "FUTURE_GAIN",
    "FUTURE_LOSS",
)


def upgrade() -> None:
    op.add_column(
        "event_cashflow", sa.Column("derivative_code", sa.Text(), nullable=True)
    )
    types = ", ".join(f"'{name}'" for name in sorted(DERIVATIVE_EVENTS))
    op.create_check_constraint(
        CODE_CHECK,
        "event_cashflow",
        f"derivative_code IS NULL OR event_type IN ({types})",
    )


def downgrade() -> None:
    op.drop_constraint(CODE_CHECK, "event_cashflow", type_="check")
    op.drop_column("event_cashflow", "derivative_code")
