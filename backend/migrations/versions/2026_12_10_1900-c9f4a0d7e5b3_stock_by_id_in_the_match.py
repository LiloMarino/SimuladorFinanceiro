"""stock by id in the match

Revision ID: c9f4a0d7e5b3
Revises: b8e3f9c6d4a2
Create Date: 2026-12-10 19:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "c9f4a0d7e5b3"
down_revision: str | Sequence[str] | None = "b8e3f9c6d4a2"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def _stock_reference(table: str, *, nullable: bool) -> None:
    """A coluna da tabela para a ação, sem `ondelete`: a cascata da partida leva a linha e a
    ação criada na mesma instrução."""
    op.add_column(table, sa.Column("stock_id", sa.Integer(), nullable=nullable))
    op.create_foreign_key(
        f"{table}_stock_id_fkey",
        table,
        "stock",
        ["stock_id"],
        ["id"],
        onupdate="CASCADE",
    )


def upgrade() -> None:
    _require_no_simulations(
        "A migration que aponta cada citação de ação para a linha dela converte a "
        "estrutura e não migra partidas gravadas: esvazie as partidas antes."
    )

    _stock_reference("strategy_log", nullable=True)
    op.drop_column("strategy_log", "ticker")

    _stock_reference("chart_drawings", nullable=False)
    op.drop_index("chart_drawings_player_ticker_idx", table_name="chart_drawings")
    op.drop_column("chart_drawings", "ticker")
    op.create_index(
        "chart_drawings_player_stock_idx",
        "chart_drawings",
        ["simulation_id", "player_id", "stock_id"],
    )

    _stock_reference("house_recommendations", nullable=False)
    op.drop_column("house_recommendations", "ticker")

    op.drop_column("news", "tickers")
    op.create_table(
        "news_stocks",
        sa.Column("news_id", sa.BigInteger(), nullable=False),
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["news_id"],
            ["news.id"],
            name="news_stocks_news_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stock.id"],
            name="news_stocks_stock_id_fkey",
            onupdate="CASCADE",
        ),
        sa.PrimaryKeyConstraint("news_id", "stock_id", name="news_stocks_pkey"),
    )
    op.create_index("news_stocks_stock_idx", "news_stocks", ["stock_id"])


def downgrade() -> None:
    _require_no_simulations(
        "A volta da citação de ação por ticker converte só a estrutura e não migra "
        "partidas gravadas: esvazie as partidas antes."
    )

    op.drop_index("news_stocks_stock_idx", table_name="news_stocks")
    op.drop_table("news_stocks")
    op.add_column(
        "news",
        sa.Column("tickers", postgresql.ARRAY(sa.Text()), nullable=False),
    )

    op.add_column(
        "house_recommendations", sa.Column("ticker", sa.Text(), nullable=False)
    )
    op.drop_constraint(
        "house_recommendations_stock_id_fkey",
        "house_recommendations",
        type_="foreignkey",
    )
    op.drop_column("house_recommendations", "stock_id")

    op.drop_index("chart_drawings_player_stock_idx", table_name="chart_drawings")
    op.add_column("chart_drawings", sa.Column("ticker", sa.Text(), nullable=False))
    op.create_index(
        "chart_drawings_player_ticker_idx",
        "chart_drawings",
        ["simulation_id", "player_id", "ticker"],
    )
    op.drop_constraint(
        "chart_drawings_stock_id_fkey", "chart_drawings", type_="foreignkey"
    )
    op.drop_column("chart_drawings", "stock_id")

    op.add_column("strategy_log", sa.Column("ticker", sa.Text(), nullable=True))
    op.drop_constraint("strategy_log_stock_id_fkey", "strategy_log", type_="foreignkey")
    op.drop_column("strategy_log", "stock_id")
