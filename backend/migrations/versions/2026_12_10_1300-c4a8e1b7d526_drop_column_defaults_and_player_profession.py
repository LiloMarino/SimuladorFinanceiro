"""drop column defaults and player profession

Revision ID: c4a8e1b7d526
Revises: b2e6d9f4a173
Create Date: 2026-12-10 13:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "c4a8e1b7d526"
down_revision: str | Sequence[str] | None = "b2e6d9f4a173"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Os tipos já existem no banco: a migration só troca o valor padrão da coluna
CURRENCY = postgresql.ENUM("BRL", "USD", name="currency", create_type=False)
ASSET_ORIGIN = postgresql.ENUM(
    "DOMESTIC", "FOREIGN", name="asset_origin", create_type=False
)


def upgrade() -> None:
    op.alter_column(
        "stock",
        "currency",
        existing_type=CURRENCY,
        existing_nullable=False,
        server_default=None,
    )
    op.alter_column(
        "stock",
        "origin",
        existing_type=ASSET_ORIGIN,
        existing_nullable=False,
        server_default=None,
    )
    op.alter_column(
        "news",
        "tickers",
        existing_type=postgresql.ARRAY(sa.Text()),
        existing_nullable=False,
        server_default=None,
    )
    op.alter_column(
        "news",
        "party_abbrs",
        existing_type=postgresql.ARRAY(sa.Text()),
        existing_nullable=False,
        server_default=None,
    )
    op.alter_column(
        "fund_assemblies",
        "agenda",
        existing_type=sa.Text(),
        existing_nullable=False,
        server_default=None,
    )
    # A profissão atual do jogador é a do último período
    op.drop_column("simulation_players", "profession")


def downgrade() -> None:
    op.add_column(
        "simulation_players", sa.Column("profession", sa.Text(), nullable=True)
    )
    op.execute(
        """
        UPDATE simulation_players AS player
        SET profession = (
            SELECT period.profession
            FROM profession_periods AS period
            WHERE period.simulation_id = player.simulation_id
              AND period.user_id = player.user_id
            ORDER BY period.start_date DESC
            LIMIT 1
        )
        """
    )
    op.alter_column(
        "fund_assemblies",
        "agenda",
        existing_type=sa.Text(),
        existing_nullable=False,
        server_default=sa.text("'REPLACE_MANAGER'"),
    )
    op.alter_column(
        "news",
        "party_abbrs",
        existing_type=postgresql.ARRAY(sa.Text()),
        existing_nullable=False,
        server_default=sa.text("'{}'::text[]"),
    )
    op.alter_column(
        "news",
        "tickers",
        existing_type=postgresql.ARRAY(sa.Text()),
        existing_nullable=False,
        server_default=sa.text("'{}'::text[]"),
    )
    op.alter_column(
        "stock",
        "origin",
        existing_type=ASSET_ORIGIN,
        existing_nullable=False,
        server_default=sa.text("'DOMESTIC'"),
    )
    op.alter_column(
        "stock",
        "currency",
        existing_type=CURRENCY,
        existing_nullable=False,
        server_default=sa.text("'BRL'"),
    )
