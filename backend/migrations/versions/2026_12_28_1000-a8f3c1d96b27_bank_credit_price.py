"""juro do banco: o plano perde o empréstimo a jogadores e o mês do banco guarda o atrasado

Revision ID: a8f3c1d96b27
Revises: d5a9c3e71b48
Create Date: 2026-12-28 10:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a8f3c1d96b27"
down_revision: str | Sequence[str] | None = "d5a9c3e71b48"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "bank_months",
        sa.Column("overdue", sa.Numeric(precision=20, scale=6), nullable=True),
    )
    # O plano é lido sem chave desconhecida
    op.execute(
        "UPDATE banks SET plan = plan - 'lend_to_players' - 'player_discount'"
        " - 'player_reserve'"
    )


def downgrade() -> None:
    op.execute(
        "UPDATE banks SET plan = (plan - 'credit_adjustment') || jsonb_build_object("
        "'lend_to_players', false, 'player_discount', '0', 'player_reserve', '0.25')"
    )
    op.execute(
        "UPDATE banks SET state = jsonb_set(state, '{cells}',"
        " (SELECT jsonb_agg(cell - 'adjustment' ORDER BY position)"
        " FROM jsonb_array_elements(state -> 'cells') WITH ORDINALITY"
        " AS held (cell, position)))"
        " WHERE jsonb_array_length(state -> 'cells') > 0"
    )
    op.drop_column("bank_months", "overdue")
