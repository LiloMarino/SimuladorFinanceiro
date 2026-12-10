"""stock of the simulation

Revision ID: b8e3f9c6d4a2
Revises: a7d2e8b5c391
Create Date: 2026-12-10 18:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "b8e3f9c6d4a2"
down_revision: str | Sequence[str] | None = "a7d2e8b5c391"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def _stock_reference(table: str, *, ondelete: str | None) -> None:
    """A chave da tabela para a ação; apagar a partida leva as ações dela, e as linhas que
    apontam para elas saem na mesma instrução."""
    name = f"{table}_stock_id_fkey"
    op.drop_constraint(name, table, type_="foreignkey")
    op.create_foreign_key(
        name,
        table,
        "stock",
        ["stock_id"],
        ["id"],
        onupdate="CASCADE",
        ondelete=ondelete,
    )


def upgrade() -> None:
    _require_no_simulations(
        "A migration que dá a ação criada à partida converte a estrutura e não "
        "migra partidas gravadas: esvazie as partidas antes."
    )

    # As ações que já existem são o catálogo: a coluna nasce vazia
    op.add_column("stock", sa.Column("simulation_id", sa.BigInteger()))
    op.create_foreign_key(
        "stock_simulation_id_fkey",
        "stock",
        "simulations",
        ["simulation_id"],
        ["id"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )
    op.drop_constraint("stock_ticker_key", "stock", type_="unique")
    op.create_unique_constraint(
        "stock_ticker_key",
        "stock",
        ["simulation_id", "ticker"],
        postgresql_nulls_not_distinct=True,
    )
    op.create_unique_constraint(
        "stock_simulation_id_id_key", "stock", ["simulation_id", "id"]
    )

    # Preço e evento corporativo saem com a ação; lançamentos e gestora confirmam no fim
    # da instrução, quando a mesma cascata já os apagou
    _stock_reference("stock_price_history", ondelete="CASCADE")
    _stock_reference("stock_corporate_event", ondelete="CASCADE")
    _stock_reference("event_cashflow", ondelete=None)
    _stock_reference("event_equity", ondelete=None)

    # A cota é sempre da partida da gestora, e o nome da gestora é o da cota
    op.drop_constraint("funds_stock_id_fkey", "funds", type_="foreignkey")
    op.create_foreign_key(
        "funds_stock_fkey",
        "funds",
        "stock",
        ["simulation_id", "stock_id"],
        ["simulation_id", "id"],
        onupdate="CASCADE",
    )
    op.drop_column("funds", "name")


def downgrade() -> None:
    _require_no_simulations(
        "A volta da ação sem partida converte só a estrutura e não migra partidas "
        "gravadas: esvazie as partidas antes."
    )
    op.add_column("funds", sa.Column("name", sa.Text(), nullable=False))
    op.drop_constraint("funds_stock_fkey", "funds", type_="foreignkey")
    op.create_foreign_key(
        "funds_stock_id_fkey",
        "funds",
        "stock",
        ["stock_id"],
        ["id"],
        onupdate="CASCADE",
        ondelete="RESTRICT",
    )

    for table in (
        "event_equity",
        "event_cashflow",
        "stock_corporate_event",
        "stock_price_history",
    ):
        _stock_reference(table, ondelete="RESTRICT")

    op.drop_constraint("stock_simulation_id_id_key", "stock", type_="unique")
    op.drop_constraint("stock_ticker_key", "stock", type_="unique")
    op.create_unique_constraint("stock_ticker_key", "stock", ["ticker"])
    op.drop_constraint("stock_simulation_id_fkey", "stock", type_="foreignkey")
    op.drop_column("stock", "simulation_id")
