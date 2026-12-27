"""conquistas do banco e de opções e futuros

Revision ID: f4b8c1d7a2e6
Revises: c4f8a1d27e60
Create Date: 2026-12-27 16:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "f4b8c1d7a2e6"
down_revision: str | Sequence[str] | None = "c4f8a1d27e60"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Na ordem em que entram no tipo `achievement_code`
NEW_CODES: tuple[str, ...] = (
    "first_time_banker",
    "too_big_to_break",
    "stress_test",
    "air_bag",
    "winning_ticket",
    "drip_drip",
    "turned_to_dust",
    "laplace_demon",
)

# As tabelas que guardam o código da conquista
TABLES: tuple[str, ...] = ("achievements", "achievement_progress")


def upgrade() -> None:
    for code in NEW_CODES:
        op.execute(f"ALTER TYPE achievement_code ADD VALUE IF NOT EXISTS '{code}'")


def downgrade() -> None:
    codes = (
        op.get_bind()
        .execute(sa.text("SELECT unnest(enum_range(NULL::achievement_code))::text"))
        .scalars()
    )
    labels = ", ".join(f"'{code}'" for code in codes if code not in NEW_CODES)
    for table in TABLES:
        op.execute(f"DELETE FROM {table} WHERE code::text NOT IN ({labels})")
    op.execute("ALTER TYPE achievement_code RENAME TO achievement_code_old")
    op.execute(f"CREATE TYPE achievement_code AS ENUM ({labels})")
    for table in TABLES:
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN code TYPE achievement_code"
            " USING code::text::achievement_code"
        )
    op.execute("DROP TYPE achievement_code_old")
