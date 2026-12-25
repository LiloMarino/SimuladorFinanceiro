"""opções e contratos futuros

Revision ID: b7d2e4a91c05
Revises: 1325437de101
Create Date: 2026-12-25 12:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "b7d2e4a91c05"
down_revision: str | Sequence[str] | None = "1325437de101"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Os lançamentos da opção, que citam a ação
OPTION_EVENTS: tuple[str, ...] = (
    "OPTION_BUY",
    "OPTION_SELL",
    "OPTION_BUY_FORCED",
    "OPTION_EXPIRY_RECEIVED",
    "OPTION_EXPIRY_PAID",
)
# Os lançamentos novos, na ordem em que entram no tipo, e o lançamento sem ativo que
# move o caixa do mesmo jeito, usado na descida
CASH_EVENTS: dict[str, str] = {
    "OPTION_BUY": "DEBUG_WITHDRAW",
    "OPTION_SELL": "DEBUG_DEPOSIT",
    "OPTION_BUY_FORCED": "DEBUG_WITHDRAW",
    "OPTION_EXPIRY_RECEIVED": "DEBUG_DEPOSIT",
    "OPTION_EXPIRY_PAID": "DEBUG_WITHDRAW",
    "DERIVATIVE_GUARANTEE_LOCK": "DEBUG_WITHDRAW",
    "DERIVATIVE_GUARANTEE_RELEASE": "DEBUG_DEPOSIT",
    "FUTURE_GAIN": "DEBUG_DEPOSIT",
    "FUTURE_LOSS": "DEBUG_WITHDRAW",
}
CASH_EVENTS_AFTER = "LEVERAGE_FORCED_SALE"

STOCK_CHECK = "event_cashflow_stock_by_type_check"
OLD_STOCK_TYPES: tuple[str, ...] = (
    "DIVIDEND",
    "FUND_BUYBACK",
    "FUND_SUBSCRIPTION",
    "LEVERAGE_COLLATERAL_LOCK",
    "LEVERAGE_COLLATERAL_RELEASE",
    "LEVERAGE_FI_BLOCK",
    "LEVERAGE_FI_UNBLOCK",
    "LEVERAGE_FORCED_BUYBACK",
    "LEVERAGE_FORCED_SALE",
    "LEVERAGE_LOAN_CAPITALIZED",
    "LEVERAGE_LOAN_PAYMENT",
    "LEVERAGE_LOAN_PROCEEDS",
    "MARGIN_INTEREST",
    "ORDER_RESERVE",
    "ORDER_RESERVE_REFUND",
    "SHORT_DIVIDEND_PAID",
    "SHORT_RENTAL_INCOME",
    "SHORT_RENTAL_PAID",
    "SPLIT_FRACTION_SALE",
    "STOCK_BUY",
    "STOCK_BUY_FORCED",
    "STOCK_COVER",
    "STOCK_SELL",
    "STOCK_SELL_FORCED",
    "STOCK_SHORT_SELL",
)

EVENT_TYPES: tuple[str, ...] = (
    "OPTION_TRADE",
    "FUTURE_TRADE",
    "OPTION_FORCED_CLOSE",
    "FUTURE_FORCED_CLOSE",
    "OPTION_EXPIRY",
    "FUTURE_EXPIRY",
    "OPTION_ADJUSTMENT",
    "FUTURE_SETTLEMENT",
    "GUARANTEE",
    "CALL",
    "TRANSFER",
)
OPTION_KINDS: tuple[str, ...] = ("CALL", "PUT")
CONTRACTS: tuple[str, ...] = ("INDEX", "DOLLAR")

MONEY = sa.Numeric(precision=20, scale=6)
QUANTITY = sa.Numeric(precision=20, scale=8)

EQUITY_PARTS = (
    "equity_stock + equity_fii + equity_etf + equity_bdr + equity_crypto + equity_fund"
)
OLD_EQUITY = f"{EQUITY_PARTS} + short_value + collateral_cash - margin_loan"
NEW_EQUITY = f"{OLD_EQUITY} + derivative_value + derivative_guarantee"
SNAPSHOT_COLUMNS: tuple[str, ...] = ("derivative_value", "derivative_guarantee")


def _cash_types() -> list[str]:
    """Os valores do tipo pelo catálogo, que os lê mesmo quando uma revisão anterior os
    acrescentou na mesma transação."""
    return list(
        op.get_bind()
        .execute(
            sa.text(
                "SELECT enumlabel FROM pg_enum"
                " WHERE enumtypid = CAST('cashflow_event_type' AS regtype)"
                " ORDER BY enumsortorder"
            )
        )
        .scalars()
    )


def _recreate_cash_types(values: Sequence[str], stock_types: Sequence[str]) -> None:
    """Refaz o tipo dos lançamentos com os valores dados, na ordem dada, com os CHECKs
    da tabela fora durante a troca; o CHECK do ativo volta com `stock_types`. O tipo
    novo já vale na mesma transação, inclusive dentro de um CHECK."""
    checks = (
        op.get_bind()
        .execute(
            sa.text(
                "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint"
                " WHERE conrelid = CAST('event_cashflow' AS regclass) AND contype = 'c'"
            )
        )
        .all()
    )
    for check, _ in checks:
        op.drop_constraint(check, "event_cashflow", type_="check")
    op.execute("ALTER TYPE cashflow_event_type RENAME TO cashflow_event_type_old")
    labels = ", ".join(f"'{value}'" for value in values)
    op.execute(f"CREATE TYPE cashflow_event_type AS ENUM ({labels})")
    for column in ("event_type", "covered_type"):
        op.execute(
            f"ALTER TABLE event_cashflow ALTER COLUMN {column} TYPE cashflow_event_type"
            f" USING {column}::text::cashflow_event_type"
        )
    op.execute("DROP TYPE cashflow_event_type_old")
    for check, definition in checks:
        if check != STOCK_CHECK:
            op.execute(
                f"ALTER TABLE event_cashflow ADD CONSTRAINT {check} {definition}"
            )
    types = ", ".join(f"'{value}'" for value in sorted(stock_types))
    op.create_check_constraint(
        STOCK_CHECK,
        "event_cashflow",
        f"(stock_id IS NOT NULL) = (event_type IN ({types}))",
    )


def _recreate_totals(equity: str) -> None:
    """As colunas que o banco soma nascem de novo com a expressão de `equity`."""
    totals = {
        "total_equity": equity,
        "total_networth": f"total_cash + {equity} + total_fixed + total_locked - total_debt",
    }
    for name in totals:
        op.drop_column("snapshots", name)
    for name, expression in totals.items():
        op.add_column(
            "snapshots",
            sa.Column(
                name, MONEY, sa.Computed(expression, persisted=True), nullable=False
            ),
        )


def upgrade() -> None:
    values = _cash_types()
    position = values.index(CASH_EVENTS_AFTER) + 1
    values[position:position] = CASH_EVENTS
    _recreate_cash_types(values, (*OLD_STOCK_TYPES, *OPTION_EVENTS))

    op.create_table(
        "event_derivative",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("stock_id", sa.Integer(), nullable=True),
        sa.Column(
            "event_type",
            postgresql.ENUM(*EVENT_TYPES, name="derivative_event_type"),
            nullable=False,
        ),
        sa.Column(
            "option_kind",
            postgresql.ENUM(*OPTION_KINDS, name="option_kind"),
            nullable=True,
        ),
        sa.Column(
            "contract",
            postgresql.ENUM(*CONTRACTS, name="future_contract"),
            nullable=True,
        ),
        sa.Column("expiry", sa.Date(), nullable=False),
        sa.Column("strike", MONEY, nullable=True),
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("quantity", QUANTITY, nullable=False),
        sa.Column("covered", QUANTITY, nullable=False),
        sa.Column("cost", MONEY, nullable=False),
        sa.Column("mark", MONEY, nullable=False),
        sa.Column("guarantee", MONEY, nullable=False),
        sa.Column("shortfall", MONEY, nullable=False),
        sa.Column("price", MONEY, nullable=False),
        sa.Column("result", MONEY, nullable=False),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.CheckConstraint(
            "(stock_id IS NULL) = (contract IS NOT NULL)"
            " AND (stock_id IS NULL) = (option_kind IS NULL)"
            " AND (stock_id IS NULL) = (strike IS NULL)",
            name="event_derivative_asset_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="event_derivative_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="event_derivative_stock_id_fkey",
            onupdate="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="event_derivative_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="event_derivative_pkey"),
    )
    op.create_index(
        "event_derivative_simulation_player_idx",
        "event_derivative",
        ["simulation_id", "player_id", "event_date"],
    )

    for name in SNAPSHOT_COLUMNS:
        op.add_column(
            "snapshots",
            sa.Column(name, MONEY, server_default=sa.text("0"), nullable=False),
        )
    _recreate_totals(NEW_EQUITY)


def downgrade() -> None:
    _recreate_totals(OLD_EQUITY)
    for name in SNAPSHOT_COLUMNS:
        op.drop_column("snapshots", name)

    op.drop_table("event_derivative")
    for name in ("derivative_event_type", "option_kind", "future_contract"):
        op.execute(f"DROP TYPE {name}")

    # Cada lançamento vira um que o schema antigo tem e que move o caixa do mesmo jeito
    op.drop_constraint(STOCK_CHECK, "event_cashflow", type_="check")
    for value, fallback in CASH_EVENTS.items():
        op.execute(
            f"UPDATE event_cashflow SET event_type = '{fallback}', stock_id = NULL"
            f" WHERE event_type::text = '{value}'"
        )
        op.execute(
            f"UPDATE event_cashflow SET covered_type = '{fallback}'"
            f" WHERE covered_type::text = '{value}'"
        )
    _recreate_cash_types(
        [value for value in _cash_types() if value not in CASH_EVENTS], OLD_STOCK_TYPES
    )
