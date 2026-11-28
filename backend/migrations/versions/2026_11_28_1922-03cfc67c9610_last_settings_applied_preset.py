"""last settings applied preset

Revision ID: 03cfc67c9610
Revises: e6a1c4d8b235
Create Date: 2026-11-28 19:22:01.255713
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "03cfc67c9610"
down_revision: str | Sequence[str] | None = "e6a1c4d8b235"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "last_simulation_settings",
        sa.Column("applied_preset_id", sa.Integer(), nullable=True),
    )
    op.create_foreign_key(
        "last_simulation_settings_applied_preset_id_fkey",
        "last_simulation_settings",
        "preset",
        ["applied_preset_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "last_simulation_settings_applied_preset_id_fkey",
        "last_simulation_settings",
        type_="foreignkey",
    )
    op.drop_column("last_simulation_settings", "applied_preset_id")
