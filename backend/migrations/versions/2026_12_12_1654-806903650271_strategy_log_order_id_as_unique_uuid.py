"""strategy log order id as unique uuid

Revision ID: 806903650271
Revises: 2c1e85a4f765
Create Date: 2026-12-12 16:54:19.273729
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "806903650271"
down_revision: str | Sequence[str] | None = "2c1e85a4f765"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.alter_column(
        "strategy_logs",
        "order_id",
        existing_type=sa.TEXT(),
        type_=sa.Uuid(as_uuid=False),
        existing_nullable=True,
        postgresql_using="order_id::uuid",
    )
    op.drop_index(op.f("strategy_logs_order_idx"), table_name="strategy_logs")
    op.create_index(
        "strategy_logs_order_key",
        "strategy_logs",
        ["simulation_id", "order_id"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("strategy_logs_order_key", table_name="strategy_logs")
    op.create_index(
        op.f("strategy_logs_order_idx"),
        "strategy_logs",
        ["simulation_id", "order_id"],
        unique=False,
    )
    op.alter_column(
        "strategy_logs",
        "order_id",
        existing_type=sa.Uuid(as_uuid=False),
        type_=sa.TEXT(),
        existing_nullable=True,
        postgresql_using="order_id::text",
    )
