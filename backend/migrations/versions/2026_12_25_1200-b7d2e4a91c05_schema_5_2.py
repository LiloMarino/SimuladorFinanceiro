"""schema da 5.2: dinheiro dos investidores e risco das gestoras, vida e profissão, opções e futuros

Revision ID: b7d2e4a91c05
Revises: 5b1e7c2d9a04
Create Date: 2026-12-25 12:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "b7d2e4a91c05"
down_revision: str | Sequence[str] | None = "5b1e7c2d9a04"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RISK_TYPES: tuple[str, ...] = ("CONSERVATIVE", "STOCK", "MULTIMARKET")
# O que a troca de tipo e a quebra noticiam
NEWS_TYPES: tuple[str, ...] = ("FUND_RISK_TYPE_CHANGED", "FUND_BROKE")

OLD_AGENDAS: tuple[str, ...] = ("REPLACE_MANAGER", "FEE_INCREASE", "MERGE")
NEW_AGENDAS: tuple[str, ...] = (*OLD_AGENDAS, "RISK_TYPE_CHANGE")

RISK_CHECK = "fund_assemblies_risk_types_by_agenda_check"
RISK_CONDITION = (
    "num_nonnulls(previous_risk_type, proposed_risk_type)"
    " = (CASE WHEN agenda = 'RISK_TYPE_CHANGE' THEN 2 ELSE 0 END)"
)


# Onde as regras de partida ficam gravadas: tabela e coluna
RULES: tuple[tuple[str, str], ...] = (
    ("simulations", "rules"),
    ("last_simulation_settings", "settings"),
    ("presets", "config"),
)
# As chaves que dizem que o preset guarda o grupo das expansões
EXPANSION_KEYS: tuple[str, ...] = (
    "government_enabled",
    "funds_enabled",
    "fund_max_management_fee",
    "fund_max_performance_fee",
    "fund_grace_months",
    "fund_min_market_share",
    "first_election",
    "computer_difficulty",
    "poll_margin",
    "initial_account",
    "selic_control",
    "government_intensity",
)
INCOME_GAME = "'FINANCIAL_INDEPENDENCE'"


# Os lançamentos da opção, que citam a ação
OPTION_EVENTS: tuple[str, ...] = (
    "OPTION_BUY",
    "OPTION_SELL",
    "OPTION_BUY_FORCED",
    "OPTION_EXPIRY_RECEIVED",
    "OPTION_EXPIRY_PAID",
)
# Os lançamentos novos, pelo vizinho que os antecede no tipo (None = no fim), cada um com o
# lançamento sem ativo que move o caixa do mesmo jeito, usado na descida
CASH_EVENTS_AFTER: dict[str | None, dict[str, str]] = {
    "SALARY": {"THIRTEENTH_SALARY": "SALARY"},
    "LEVERAGE_FORCED_SALE": {
        "OPTION_BUY": "DEBUG_WITHDRAW",
        "OPTION_SELL": "DEBUG_DEPOSIT",
        "OPTION_BUY_FORCED": "DEBUG_WITHDRAW",
        "OPTION_EXPIRY_RECEIVED": "DEBUG_DEPOSIT",
        "OPTION_EXPIRY_PAID": "DEBUG_WITHDRAW",
        "DERIVATIVE_GUARANTEE_LOCK": "DEBUG_WITHDRAW",
        "DERIVATIVE_GUARANTEE_RELEASE": "DEBUG_DEPOSIT",
        "FUTURE_GAIN": "DEBUG_DEPOSIT",
        "FUTURE_LOSS": "DEBUG_WITHDRAW",
    },
    None: {
        "FUND_DEBT_ABSORBED": "DEBUG_DEPOSIT",
        "FUND_CASH_SEIZED": "DEBUG_WITHDRAW",
    },
}
CASH_EVENTS: dict[str, str] = {
    value: fallback
    for group in CASH_EVENTS_AFTER.values()
    for value, fallback in group.items()
}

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


def _risk_type() -> postgresql.ENUM:
    return postgresql.ENUM(*RISK_TYPES, name="fund_risk_type", create_type=False)


def _recreate_type(
    name: str,
    values: Sequence[str],
    table: str,
    columns: Sequence[str],
    replaced: dict[str, str] | None = None,
) -> None:
    """Refaz um tipo nativo com os valores dados, na ordem dada, com os CHECKs da tabela
    fora durante a troca: voltam como estavam, ou com a condição de `replaced`. O tipo
    novo já vale na mesma transação, inclusive dentro de um CHECK."""
    checks = (
        op.get_bind()
        .execute(
            sa.text(
                "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint"
                " WHERE conrelid = CAST(:table AS regclass) AND contype = 'c'"
            ),
            {"table": table},
        )
        .all()
    )
    for check, _ in checks:
        op.drop_constraint(check, table, type_="check")
    op.execute(f"ALTER TYPE {name} RENAME TO {name}_old")
    labels = ", ".join(f"'{value}'" for value in values)
    op.execute(f"CREATE TYPE {name} AS ENUM ({labels})")
    for column in columns:
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN {column} TYPE {name}"
            f" USING {column}::text::{name}"
        )
    op.execute(f"DROP TYPE {name}_old")
    definitions = {check: definition for check, definition in checks} | (replaced or {})
    for check, definition in definitions.items():
        op.execute(f"ALTER TABLE {table} ADD CONSTRAINT {check} {definition}")


def _life_enabled(column: str) -> str:
    """Só quem joga o viver de renda tinha salário e despesa."""
    return f"jsonb_build_object('life_enabled', coalesce({column} ->> 'game_type' = {INCOME_GAME}, false))"


def _values(name: str) -> list[str]:
    """Os valores de um tipo pelo catálogo, que os lê mesmo quando entraram na mesma transação."""
    return list(
        op.get_bind()
        .execute(
            sa.text(
                "SELECT enumlabel FROM pg_enum"
                " WHERE enumtypid = CAST(:name AS regtype) ORDER BY enumsortorder"
            ),
            {"name": name},
        )
        .scalars()
    )


def _recreate_cash_types(values: Sequence[str], stock_types: Sequence[str]) -> None:
    """Refaz o tipo dos lançamentos; os de `stock_types` são os que citam um ativo."""
    types = ", ".join(f"'{value}'" for value in sorted(stock_types))
    _recreate_type(
        "cashflow_event_type",
        values,
        "event_cashflow",
        ("event_type", "covered_type"),
        {STOCK_CHECK: f"CHECK ((stock_id IS NOT NULL) = (event_type IN ({types})))"},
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


def _upgrade_funds() -> None:
    op.create_table(
        "fund_investor_pools",
        sa.Column(
            "simulation_id", sa.BigInteger(), autoincrement=False, nullable=False
        ),
        sa.Column("total", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("used", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("returned", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("counted", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="fund_investor_pools_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("simulation_id", name="fund_investor_pools_pkey"),
    )
    # As partidas que já existem seguem com o formador de mercado sem limite: a regra ausente
    # assume o padrão, ligada, que vale para as partidas novas
    op.execute(
        "UPDATE simulations SET rules = rules"
        " || jsonb_build_object('fund_investor_pool_enabled', false)"
    )
    op.execute(
        "CREATE TYPE fund_risk_type AS ENUM"
        f" ({', '.join(repr(value) for value in RISK_TYPES)})"
    )
    # As gestoras das partidas salvas abrem como conservadoras, o padrão da coluna
    op.add_column(
        "funds",
        sa.Column(
            "risk_type",
            _risk_type(),
            server_default=sa.text("'CONSERVATIVE'"),
            nullable=False,
        ),
    )
    # O pregão em que a gestora quebrou
    op.add_column("funds", sa.Column("broken_on", sa.Date(), nullable=True))
    op.add_column(
        "funds",
        sa.Column(
            "month_leverage_costs",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )
    _recreate_type("fund_assembly_agenda", NEW_AGENDAS, "fund_assemblies", ("agenda",))
    for name in ("previous_risk_type", "proposed_risk_type"):
        op.add_column("fund_assemblies", sa.Column(name, _risk_type(), nullable=True))
    op.create_check_constraint(RISK_CHECK, "fund_assemblies", RISK_CONDITION)
    op.execute(
        "ALTER TYPE news_type ADD VALUE IF NOT EXISTS 'FUND_RISK_TYPE_CHANGED'"
        " AFTER 'FUND_FEE_CHANGED'"
    )
    op.execute(
        "ALTER TYPE news_type ADD VALUE IF NOT EXISTS 'FUND_BROKE' AFTER 'FUND_MERGED'"
    )
    op.execute("ALTER TYPE credit_event_type ADD VALUE IF NOT EXISTS 'WRITE_OFF'")


def _upgrade_life() -> None:
    for table, column in RULES[:2]:
        op.execute(f"UPDATE {table} SET {column} = {column} || {_life_enabled(column)}")
    # O preset guarda só os grupos escolhidos: a regra entra onde o grupo das expansões
    # existe e onde o tipo a exige
    keys = ", ".join(f"'{key}'" for key in EXPANSION_KEYS)
    op.execute(
        f"UPDATE presets SET config = config || {_life_enabled('config')}"
        f" WHERE config ->> 'game_type' = {INCOME_GAME}"
        f" OR jsonb_exists_any(config, ARRAY[{keys}])"
    )


def _upgrade_derivatives() -> None:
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


def upgrade() -> None:
    values = _values("cashflow_event_type")
    for neighbor, events in CASH_EVENTS_AFTER.items():
        position = values.index(neighbor) + 1 if neighbor else len(values)
        values[position:position] = events
    _recreate_cash_types(values, (*OLD_STOCK_TYPES, *OPTION_EVENTS))
    _upgrade_funds()
    _upgrade_life()
    _upgrade_derivatives()


def _downgrade_derivatives() -> None:
    _recreate_totals(OLD_EQUITY)
    for name in SNAPSHOT_COLUMNS:
        op.drop_column("snapshots", name)

    op.drop_table("event_derivative")
    for name in ("derivative_event_type", "option_kind", "future_contract"):
        op.execute(f"DROP TYPE {name}")


def _downgrade_cash() -> None:
    """Cada lançamento vira um que o schema antigo tem e que move o caixa do mesmo jeito."""
    # A troca do tipo devolve este CHECK, com os lançamentos antigos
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
        [value for value in _values("cashflow_event_type") if value not in CASH_EVENTS],
        OLD_STOCK_TYPES,
    )


def _downgrade_funds() -> None:
    # As manchetes que o tipo antigo não tem saem
    for value in NEWS_TYPES:
        op.execute(f"DELETE FROM news WHERE news_type::text = '{value}'")
    kept = [value for value in _values("news_type") if value not in NEWS_TYPES]
    _recreate_type("news_type", kept, "news", ("news_type",))
    # A baixa do empréstimo vira quitação
    op.execute(
        "UPDATE event_credit SET event_type = 'PAYOFF'"
        " WHERE event_type::text = 'WRITE_OFF'"
    )
    kept = [value for value in _values("credit_event_type") if value != "WRITE_OFF"]
    _recreate_type("credit_event_type", kept, "event_credit", ("event_type",))
    op.drop_constraint(RISK_CHECK, "fund_assemblies", type_="check")
    for name in ("proposed_risk_type", "previous_risk_type"):
        op.drop_column("fund_assemblies", name)
    # A pauta que o tipo antigo não tem sai com os votos dela
    op.execute("DELETE FROM fund_assemblies WHERE agenda::text = 'RISK_TYPE_CHANGE'")
    _recreate_type("fund_assembly_agenda", OLD_AGENDAS, "fund_assemblies", ("agenda",))
    for name in ("month_leverage_costs", "broken_on", "risk_type"):
        op.drop_column("funds", name)
    op.execute("DROP TYPE fund_risk_type")
    op.execute("UPDATE simulations SET rules = rules - 'fund_investor_pool_enabled'")
    op.drop_table("fund_investor_pools")


def downgrade() -> None:
    _downgrade_derivatives()
    for table, column in RULES:
        op.execute(f"UPDATE {table} SET {column} = {column} - 'life_enabled'")
    _downgrade_funds()
    _downgrade_cash()
