"""series copy by simulation

Revision ID: d0a5b1e8f6c4
Revises: c9f4a0d7e5b3
Create Date: 2026-12-10 20:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "d0a5b1e8f6c4"
down_revision: str | Sequence[str] | None = "c9f4a0d7e5b3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Tabela, colunas da chave sem a partida e nome da chave primária de antes
SERIES = (
    (
        "economic_indicator_history",
        ("series", "ref_date"),
        "economic_indicator_history_pkey",
    ),
    (
        "stock_price_history",
        ("stock_id", "price_date"),
        "stock_price_history_pkey",
    ),
    (
        "stock_corporate_event",
        ("stock_id", "ex_date", "kind"),
        "stock_corporate_event_pkey",
    ),
)


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def upgrade() -> None:
    _require_no_simulations(
        "A migration que liga a cópia da série à partida converte a estrutura e "
        "não migra partidas gravadas: esvazie as partidas antes."
    )

    for table, key, primary_key in SERIES:
        # Sem partida só existe a série comum: a versão 0 vira a coluna vazia
        op.drop_constraint(primary_key, table, type_="primary")
        op.add_column(table, sa.Column("simulation_id", sa.BigInteger()))
        op.drop_column(table, "version")
        op.create_foreign_key(
            f"{table}_simulation_id_fkey",
            table,
            "simulations",
            ["simulation_id"],
            ["id"],
            onupdate="CASCADE",
            ondelete="CASCADE",
        )
        op.create_unique_constraint(
            f"{table}_key",
            table,
            [*key, "simulation_id"],
            postgresql_nulls_not_distinct=True,
        )
        op.create_index(
            f"{table}_simulation_id_idx",
            table,
            ["simulation_id"],
            postgresql_where=sa.text("simulation_id IS NOT NULL"),
        )


def downgrade() -> None:
    _require_no_simulations(
        "A volta da cópia da série sem partida converte só a estrutura e não "
        "migra partidas gravadas: esvazie as partidas antes."
    )

    for table, key, primary_key in SERIES:
        op.drop_index(f"{table}_simulation_id_idx", table_name=table)
        op.drop_constraint(f"{table}_key", table, type_="unique")
        op.drop_constraint(f"{table}_simulation_id_fkey", table, type_="foreignkey")
        op.add_column(
            table,
            sa.Column(
                "version", sa.BigInteger(), server_default=sa.text("0"), nullable=False
            ),
        )
        op.drop_column(table, "simulation_id")
        op.create_primary_key(primary_key, table, [*key, "version"])
