"""add order index to strategy log

Revision ID: 5b7e2f91c4a3
Revises: 03cfc67c9610
Create Date: 2026-11-29 15:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "5b7e2f91c4a3"
down_revision: str | Sequence[str] | None = "03cfc67c9610"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index(
        "strategy_log_order_idx",
        "strategy_log",
        ["simulation_id", "order_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("strategy_log_order_idx", table_name="strategy_log")
