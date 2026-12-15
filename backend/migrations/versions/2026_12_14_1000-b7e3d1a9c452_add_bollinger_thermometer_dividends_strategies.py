"""add bollinger, market thermometer and dividends strategy keys

Revision ID: b7e3d1a9c452
Revises: a41c7e5d9b12
Create Date: 2026-12-14 10:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "b7e3d1a9c452"
down_revision: str | Sequence[str] | None = "a41c7e5d9b12"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TYPE strategy_key ADD VALUE IF NOT EXISTS 'bollinger'")
    op.execute("ALTER TYPE strategy_key ADD VALUE IF NOT EXISTS 'market_thermometer'")
    op.execute("ALTER TYPE strategy_key ADD VALUE IF NOT EXISTS 'dividends'")


def downgrade() -> None:
    # O Postgres não remove valor de enum: o tipo segue com as chaves novas, sem uso
    pass
