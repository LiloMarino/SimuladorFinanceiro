"""add the rumor news type

Revision ID: d6b4f9a1e273
Revises: c5a8e2f7b361
Create Date: 2026-12-15 10:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "d6b4f9a1e273"
down_revision: str | Sequence[str] | None = "c5a8e2f7b361"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TYPE news_type ADD VALUE IF NOT EXISTS 'RUMOR'")


def downgrade() -> None:
    # O Postgres não remove valor de enum: o tipo segue com o valor novo, sem uso
    pass
