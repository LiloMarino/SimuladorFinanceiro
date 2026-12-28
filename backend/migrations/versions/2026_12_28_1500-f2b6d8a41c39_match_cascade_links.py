"""a manchete e a pauta de fusão saem junto da ação e da gestora que citam

Revision ID: f2b6d8a41c39
Revises: a8f3c1d96b27
Create Date: 2026-12-28 15:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "f2b6d8a41c39"
down_revision: str | Sequence[str] | None = "a8f3c1d96b27"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# (nome, tabela, tabela apontada, colunas, colunas apontadas)
LINKS: tuple[tuple[str, str, str, list[str], list[str]], ...] = (
    ("news_stocks_stock_id_fkey", "news_stocks", "stocks", ["stock_id"], ["id"]),
    (
        "fund_assembly_terms_partner_fund_fkey",
        "fund_assembly_terms",
        "funds",
        ["simulation_id", "partner_fund_id"],
        ["simulation_id", "id"],
    ),
)


def _recreate(ondelete: str | None) -> None:
    for name, table, target, columns, target_columns in LINKS:
        op.drop_constraint(name, table, type_="foreignkey")
        op.create_foreign_key(
            name,
            table,
            target,
            columns,
            target_columns,
            onupdate="CASCADE",
            ondelete=ondelete,
        )


def upgrade() -> None:
    _recreate("CASCADE")


def downgrade() -> None:
    _recreate(None)
