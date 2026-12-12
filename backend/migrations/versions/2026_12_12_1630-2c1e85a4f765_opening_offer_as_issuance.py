"""opening offer as issuance

Revision ID: 2c1e85a4f765
Revises: c72dc6764684
Create Date: 2026-12-12 16:30:58.136225
"""

from __future__ import annotations

import datetime
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "2c1e85a4f765"
down_revision: str | Sequence[str] | None = "c72dc6764684"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_KIND = postgresql.ENUM("opening", "follow_on", name="fund_issuance_kind")
# A oferta de abertura dura 5 pregões, contando o da abertura
_OFFER_SESSIONS = 5


def _offer_ends_on(listed_on: datetime.date) -> datetime.date:
    """O último pregão da oferta de abertura; pregão é dia de semana."""
    day, sessions = listed_on, 1
    while sessions < _OFFER_SESSIONS:
        day += datetime.timedelta(days=1)
        if day.weekday() < 5:
            sessions += 1
    return day


def upgrade() -> None:
    bind = op.get_bind()
    _KIND.create(bind)
    op.add_column(
        "fund_issuances",
        sa.Column("kind", _KIND, nullable=False, server_default="follow_on"),
    )
    op.alter_column("fund_issuances", "kind", server_default=None)
    op.alter_column(
        "fund_issuances", "preference_ends_on", existing_type=sa.DATE(), nullable=True
    )

    # A oferta de abertura de cada gestora listada vira a linha dela em `fund_issuances`
    listed = bind.execute(
        sa.text(
            "SELECT id, simulation_id, listed_on, offer_quotas, offer_price,"
            " offer_closed_on FROM funds WHERE listed_on IS NOT NULL"
        )
    ).all()
    for fund_id, simulation_id, listed_on, quotas, price, closed_on in listed:
        offer_id = bind.execute(
            sa.text(
                "INSERT INTO fund_issuances (simulation_id, fund_id, kind, announced_on,"
                " quotas, price, ends_on, closed_on) VALUES (:simulation_id, :fund_id,"
                " 'opening', :listed_on, :quotas, :price, :ends_on, :closed_on)"
                " RETURNING id"
            ),
            {
                "simulation_id": simulation_id,
                "fund_id": fund_id,
                "listed_on": listed_on,
                "quotas": quotas,
                "price": price,
                "ends_on": _offer_ends_on(listed_on),
                "closed_on": closed_on,
            },
        ).scalar_one()
        bind.execute(
            sa.text(
                "UPDATE fund_offer_sales SET issuance_id = :offer_id"
                " WHERE fund_id = :fund_id AND issuance_id IS NULL"
            ),
            {"offer_id": offer_id, "fund_id": fund_id},
        )

    op.create_check_constraint(
        "fund_issuances_preference_by_kind_check",
        "fund_issuances",
        "((kind = 'opening') = (preference_ends_on IS NULL))"
        " AND (kind <> 'opening' OR book_price IS NULL)",
    )
    op.create_index(
        "fund_issuances_opening_key",
        "fund_issuances",
        ["fund_id"],
        unique=True,
        postgresql_where=sa.text("kind = 'opening'"),
    )
    op.alter_column(
        "fund_offer_sales", "issuance_id", existing_type=sa.BIGINT(), nullable=False
    )
    op.drop_column("funds", "offer_closed_on")
    op.drop_column("funds", "offer_price")
    op.drop_column("funds", "offer_quotas")
    op.drop_column("funds", "offer_remaining")
    op.drop_column("funds", "listed_on")


def downgrade() -> None:
    op.add_column("funds", sa.Column("listed_on", sa.DATE(), nullable=True))
    op.add_column(
        "funds",
        sa.Column("offer_remaining", sa.NUMERIC(precision=20, scale=8), nullable=True),
    )
    op.add_column(
        "funds",
        sa.Column("offer_quotas", sa.NUMERIC(precision=20, scale=8), nullable=True),
    )
    op.add_column(
        "funds",
        sa.Column("offer_price", sa.NUMERIC(precision=20, scale=6), nullable=True),
    )
    op.add_column("funds", sa.Column("offer_closed_on", sa.DATE(), nullable=True))
    op.alter_column(
        "fund_offer_sales", "issuance_id", existing_type=sa.BIGINT(), nullable=True
    )
    # A oferta de abertura volta às colunas da gestora, com o saldo que as vendas não levaram
    op.execute(
        "UPDATE funds f SET listed_on = i.announced_on, offer_quotas = i.quotas,"
        " offer_price = i.price, offer_closed_on = i.closed_on,"
        " offer_remaining = CASE WHEN i.closed_on IS NULL THEN NULLIF(i.quotas -"
        " COALESCE((SELECT sum(s.quotas) FROM fund_offer_sales s"
        " WHERE s.issuance_id = i.id), 0), 0) END"
        " FROM fund_issuances i WHERE i.fund_id = f.id AND i.kind = 'opening'"
    )
    op.execute(
        "UPDATE fund_offer_sales s SET issuance_id = NULL FROM fund_issuances i"
        " WHERE i.id = s.issuance_id AND i.kind = 'opening'"
    )
    op.execute("DELETE FROM fund_issuances WHERE kind = 'opening'")
    op.drop_index(
        "fund_issuances_opening_key",
        table_name="fund_issuances",
        postgresql_where=sa.text("kind = 'opening'"),
    )
    op.drop_constraint(
        "fund_issuances_preference_by_kind_check", "fund_issuances", type_="check"
    )
    op.alter_column(
        "fund_issuances", "preference_ends_on", existing_type=sa.DATE(), nullable=False
    )
    op.drop_column("fund_issuances", "kind")
    _KIND.drop(op.get_bind())
