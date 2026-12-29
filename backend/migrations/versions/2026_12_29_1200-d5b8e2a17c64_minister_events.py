"""a demissão do ministro e a entrega do cargo no log do governo

Revision ID: d5b8e2a17c64
Revises: f3c8a1d6b9e2
Create Date: 2026-12-29 12:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "d5b8e2a17c64"
down_revision: str | Sequence[str] | None = "f3c8a1d6b9e2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# (valor novo, depois de qual)
ADDED: tuple[tuple[str, str], ...] = (
    ("MINISTER_DISMISSED", "DEAL_BROKEN"),
    ("MINISTER_RESIGNED", "MINISTER_DISMISSED"),
)


def upgrade() -> None:
    for value, after in ADDED:
        op.execute(
            "ALTER TYPE government_event_type"
            f" ADD VALUE IF NOT EXISTS '{value}' AFTER '{after}'"
        )


def downgrade() -> None:
    """Refaz o tipo sem os valores novos, apagando esses eventos."""
    added = tuple(value for value, _ in ADDED)
    values = (
        op.get_bind()
        .execute(
            sa.text("SELECT unnest(enum_range(NULL::government_event_type))::text")
        )
        .scalars()
    )
    labels = ", ".join(f"'{value}'" for value in values if value not in added)
    removed = ", ".join(f"'{value}'" for value in added)
    op.execute(f"DELETE FROM event_government WHERE event_type IN ({removed})")
    op.execute("ALTER TYPE government_event_type RENAME TO government_event_type_old")
    op.execute(f"CREATE TYPE government_event_type AS ENUM ({labels})")
    op.execute(
        "ALTER TABLE event_government ALTER COLUMN event_type TYPE government_event_type"
        " USING event_type::text::government_event_type"
    )
    op.execute("DROP TYPE government_event_type_old")
