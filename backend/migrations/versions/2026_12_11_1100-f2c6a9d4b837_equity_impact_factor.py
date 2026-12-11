"""equity impact factor

Revision ID: f2c6a9d4b837
Revises: b5e9d3a7c218
Create Date: 2026-12-11 11:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "f2c6a9d4b837"
down_revision: str | Sequence[str] | None = "b5e9d3a7c218"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def upgrade() -> None:
    _require_no_simulations(
        "A migration do fator de impacto cria a coluna obrigatória e não reconstrói "
        "o fator dos eventos das partidas gravadas: esvazie as partidas antes."
    )

    op.add_column(
        "event_equity", sa.Column("impact_factor", sa.Numeric(), nullable=False)
    )


def downgrade() -> None:
    _require_no_simulations(
        "A volta do fator de impacto descarta a coluna e não a refaz nas partidas "
        "gravadas: esvazie as partidas antes."
    )

    op.drop_column("event_equity", "impact_factor")
