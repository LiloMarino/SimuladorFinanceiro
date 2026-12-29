"""schema da 5.5: as empresas dos jogadores, as debêntures e a nota de risco das empresas da bolsa

Revision ID: f3c8a1d6b9e2
Revises: f2b6d8a41c39
Create Date: 2026-12-27 21:00:00.000000
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "f3c8a1d6b9e2"
down_revision: str | Sequence[str] | None = "f2b6d8a41c39"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Os tipos cujo valor novo só é usado depois desta transação: (tipo, valor, depois de)
ADDED: tuple[tuple[str, str, str | None], ...] = (
    ("investment_type", "DEBENTURE", None),
    ("investment_type", "INCENTIVIZED_DEBENTURE", None),
    ("asset_class", "COMPANY", None),
    ("news_type", "COMPANY_STOCK", "BANK_RISK"),
    ("news_type", "COMPANY_BROKE", "COMPANY_STOCK"),
    ("news_type", "DEBENTURE_GRADE", "COMPANY_BROKE"),
    ("news_type", "DEBENTURE_DEFAULT", "DEBENTURE_GRADE"),
    ("achievement_code", "first_company", None),
    ("achievement_code", "market_leader", None),
    ("achievement_code", "crisis_proof", None),
    ("achievement_code", "good_payer", None),
)

# As colunas dos tipos de `ADDED`
ADDED_COLUMNS: dict[str, tuple[tuple[str, str], ...]] = {
    "investment_type": (("fixed_income_assets", "investment_type"),),
    "asset_class": (("stocks", "asset_class"),),
    "news_type": (("news", "news_type"),),
    "achievement_code": (("achievements", "code"), ("achievement_progress", "code")),
}

# Os lançamentos novos, pelo vizinho que os antecede no tipo (None = no fim), cada um com o
# lançamento sem ativo que move o caixa do mesmo jeito, usado na descida
CASH_EVENTS_AFTER: dict[str | None, dict[str, str]] = {
    "BANK_BUYBACK": {
        "COMPANY_OFFER_PROCEEDS": "DEBUG_DEPOSIT",
        "COMPANY_MAKER_SUBSCRIPTION": "DEBUG_DEPOSIT",
        "COMPANY_SUBSCRIPTION": "DEBUG_WITHDRAW",
        "COMPANY_BUYBACK": "DEBUG_WITHDRAW",
    },
    None: {
        "COMPANY_REVENUE": "DEBUG_DEPOSIT",
        "COMPANY_MATERIAL": "DEBUG_WITHDRAW",
        "COMPANY_PAYROLL": "DEBUG_WITHDRAW",
        "COMPANY_QUALITY": "DEBUG_WITHDRAW",
        "COMPANY_FACTORY_BUILT": "DEBUG_WITHDRAW",
        "COMPANY_FACTORY_CLOSED": "DEBUG_DEPOSIT",
        "COMPANY_SEVERANCE": "DEBUG_WITHDRAW",
        "COMPANY_FINE_PAID": "DEBUG_WITHDRAW",
        "COMPANY_FINE_RECEIVED": "DEBUG_DEPOSIT",
        "COMPANY_TAX": "DEBUG_WITHDRAW",
        "COMPANY_DIVIDEND": "DEBUG_WITHDRAW",
        "COMPANY_DEBT_RAISED": "DEBUG_DEPOSIT",
        "COMPANY_DEBT_PAID": "DEBUG_WITHDRAW",
        "COMPANY_CAPITAL_OUT": "DEBUG_WITHDRAW",
        "COMPANY_CAPITAL_IN": "DEBUG_DEPOSIT",
        "DEBENTURE_CLAIM_PAYMENT": "DEBUG_DEPOSIT",
    },
}
CASH_EVENTS: dict[str, str] = {
    value: fallback
    for group in CASH_EVENTS_AFTER.values()
    for value, fallback in group.items()
}
CASH_COLUMNS: tuple[tuple[str, str], ...] = (
    ("event_cashflow", "event_type"),
    ("event_cashflow", "covered_type"),
)

# Os lançamentos novos que são a perna de uma operação com o papel da empresa, e os CHECKs do
# extrato que listam essas pernas, com a coluna que cada um exige
OPERATION_TYPES: tuple[str, ...] = ("COMPANY_SUBSCRIPTION", "COMPANY_BUYBACK")
OPERATION_CHECKS: dict[str, str] = {
    "event_cashflow_stock_by_type_check": "stock_id",
    "event_cashflow_quantity_by_type_check": "quantity",
}
CASH_LABEL = r"'(\w+)'::cashflow_event_type"

# O tipo de jogador novo já aparece nos CHECKs desta transação, e o tipo se refaz com
# as chaves e o índice parcial que dependem dele fora durante a troca
PLAYER_KIND_TABLES: tuple[str, ...] = ("players", "ventures", "funds", "banks")
PLAYER_KIND_KEYS: tuple[str, ...] = ("ventures", "funds", "banks")
SOVEREIGN_FUND_INDEX = "players_sovereign_fund_key"

# Onde as regras de partida ficam gravadas: tabela e coluna
RULES: tuple[tuple[str, str], ...] = (
    ("simulations", "rules"),
    ("last_simulation_settings", "settings"),
    ("presets", "config"),
)

OLD_EQUITY_PARTS = (
    "equity_stock + equity_fii + equity_etf + equity_bdr + equity_crypto + equity_fund"
    " + equity_bank"
)
NEW_EQUITY_PARTS = f"{OLD_EQUITY_PARTS} + equity_company"
EQUITY_ADJUSTMENTS = (
    " + short_value + collateral_cash - margin_loan"
    " + derivative_value + derivative_guarantee"
)

MONEY = sa.Numeric(precision=20, scale=6)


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


def _checks(table: str, type_name: str) -> list[tuple[str, str]]:
    """Os CHECKs da tabela que citam valores do tipo."""
    return [
        (name, definition)
        for name, definition in op.get_bind().execute(
            sa.text(
                "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint"
                " WHERE conrelid = CAST(:table AS regclass) AND contype = 'c'"
            ),
            {"table": table},
        )
        if f"::{type_name}" in definition
    ]


def _recreate_type(
    name: str,
    values: Sequence[str],
    columns: Sequence[tuple[str, str]],
    replaced: dict[str, str] | None = None,
) -> None:
    """Refaz um tipo nativo com os valores dados, na ordem dada, com os CHECKs que o
    citam fora durante a troca: voltam como estavam, ou com a condição de `replaced`.
    O tipo novo já vale na mesma transação, inclusive dentro de um CHECK."""
    checks = {table: _checks(table, name) for table, _ in columns}
    for table, constraints in checks.items():
        for check, _ in constraints:
            op.drop_constraint(check, table, type_="check")
    op.execute(f"ALTER TYPE {name} RENAME TO {name}_old")
    labels = ", ".join(f"'{value}'" for value in values)
    op.execute(f"CREATE TYPE {name} AS ENUM ({labels})")
    for table, column in columns:
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN {column} TYPE {name}"
            f" USING {column}::text::{name}"
        )
    op.execute(f"DROP TYPE {name}_old")
    for table, constraints in checks.items():
        for check, original in constraints:
            definition = (replaced or {}).get(check, original)
            op.execute(f"ALTER TABLE {table} ADD CONSTRAINT {check} {definition}")


def _recreate_cash_types(
    values: Sequence[str], change: Callable[[set[str]], set[str]]
) -> None:
    """Refaz o tipo dos lançamentos, com a lista de cada CHECK das pernas de operação
    passada por `change`."""
    replaced = {}
    for name, definition in _checks("event_cashflow", "cashflow_event_type"):
        if name in OPERATION_CHECKS:
            types = sorted(change(set(re.findall(CASH_LABEL, definition))))
            labels = ", ".join(f"'{value}'" for value in types)
            replaced[name] = (
                f"CHECK (({OPERATION_CHECKS[name]} IS NOT NULL)"
                f" = (event_type IN ({labels})))"
            )
    _recreate_type("cashflow_event_type", values, CASH_COLUMNS, replaced)


def _recreate_player_kind(values: Sequence[str], ventures: Sequence[str]) -> None:
    """Refaz o tipo de jogador; `ventures` são os tipos que a tabela das entidades aceita."""
    for table in PLAYER_KIND_KEYS:
        op.drop_constraint(f"{table}_player_kind_fkey", table, type_="foreignkey")
    op.drop_index(SOVEREIGN_FUND_INDEX, table_name="players")
    kinds = ", ".join(f"'{kind}'" for kind in ventures)
    _recreate_type(
        "player_kind",
        values,
        [(table, "kind") for table in PLAYER_KIND_TABLES],
        {"ventures_kind_check": f"CHECK (kind IN ({kinds}))"},
    )
    op.create_index(
        SOVEREIGN_FUND_INDEX,
        "players",
        ["simulation_id"],
        unique=True,
        postgresql_where=sa.text("kind = 'SOVEREIGN_FUND'"),
    )
    for table in PLAYER_KIND_KEYS:
        op.create_foreign_key(
            f"{table}_player_kind_fkey",
            table,
            "players",
            ["id", "kind"],
            ["id", "kind"],
            ondelete="CASCADE",
            onupdate="CASCADE",
        )


def _recreate_totals(parts: str) -> None:
    """As colunas que o banco de dados soma nascem de novo com as parcelas de `parts`."""
    equity = f"{parts}{EQUITY_ADJUSTMENTS}"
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


def _create_tables() -> None:
    op.create_table(
        "company_markets",
        sa.Column(
            "simulation_id", sa.BigInteger(), autoincrement=False, nullable=False
        ),
        sa.Column("total", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("counted", postgresql.JSONB(), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="company_markets_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("simulation_id", name="company_markets_pkey"),
    )
    op.create_table(
        "stock_grades",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column("month", sa.Date(), nullable=False),
        sa.Column(
            "grade",
            postgresql.ENUM(name="credit_grade", create_type=False),
            nullable=False,
        ),
        sa.Column("volatility", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("drawdown", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="stock_grades_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="stock_grades_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "simulation_id", "stock_id", "month", name="stock_grades_pkey"
        ),
    )
    op.create_table(
        "companies",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "kind",
            postgresql.ENUM(name="player_kind", create_type=False),
            nullable=False,
        ),
        sa.Column(
            "sector",
            sa.Enum("RETAIL", "BUILDER", "EXPORTER", "INDUSTRY", name="company_sector"),
            nullable=False,
        ),
        sa.Column("plan", postgresql.JSONB(), nullable=False),
        sa.Column("next_plan", postgresql.JSONB(), nullable=True),
        sa.Column("state", postgresql.JSONB(), nullable=False),
        sa.CheckConstraint("kind = 'COMPANY'", name="companies_kind_check"),
        sa.ForeignKeyConstraint(
            ["id", "kind"],
            ["players.id", "players.kind"],
            name="companies_player_kind_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "id"],
            ["ventures.simulation_id", "ventures.id"],
            name="companies_venture_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="companies_pkey"),
        sa.UniqueConstraint(
            "simulation_id", "id", name="companies_simulation_id_id_key"
        ),
    )
    op.create_table(
        "company_factories",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("company_id", sa.BigInteger(), nullable=False),
        sa.Column("opened_on", sa.Date(), nullable=False),
        sa.Column("ready_on", sa.Date(), nullable=False),
        sa.Column("cost", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("closed_on", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id", "company_id"],
            ["companies.simulation_id", "companies.id"],
            name="company_factories_company_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="company_factories_pkey"),
    )
    op.create_index(
        "company_factories_company_idx",
        "company_factories",
        ["simulation_id", "company_id"],
        unique=False,
    )
    op.create_table(
        "company_months",
        sa.Column("company_id", sa.BigInteger(), nullable=False),
        sa.Column("month", sa.Date(), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("closed_on", sa.Date(), nullable=False),
        sa.Column(
            "produced",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "sold",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "stock_units",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "price",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "material_cost_per_unit",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "revenue",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "cost_of_goods",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "quality_cost",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "depreciation",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "interest",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "fines",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "severance",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "tax",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "profit",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "payout",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "cash_change",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "cash",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "stock_value",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "factories_value",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "debt",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "equity",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("market_share", sa.Numeric(precision=7, scale=6), nullable=False),
        sa.Column(
            "sales_limit",
            sa.Enum("DEMAND", "CAPACITY", "CASH", name="company_sales_limit"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "company_id"],
            ["companies.simulation_id", "companies.id"],
            name="company_months_company_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("company_id", "month", name="company_months_pkey"),
    )
    op.create_table(
        "debentures",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("asset_id", sa.BigInteger(), nullable=False),
        sa.Column("stock_id", sa.Integer(), nullable=True),
        sa.Column("company_id", sa.BigInteger(), nullable=True),
        sa.Column("sales", postgresql.JSONB(), nullable=True),
        sa.Column(
            "kind",
            sa.Enum("COMMON", "INCENTIVIZED", name="debenture_kind"),
            nullable=False,
        ),
        sa.Column(
            "grade",
            postgresql.ENUM(name="credit_grade", create_type=False),
            nullable=False,
        ),
        sa.Column("volume", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "sold",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("issued_on", sa.Date(), nullable=False),
        sa.Column("closed_on", sa.Date(), nullable=True),
        sa.Column("defaulted_on", sa.Date(), nullable=True),
        sa.Column("investor_sales", postgresql.JSONB(), nullable=True),
        sa.CheckConstraint(
            "num_nonnulls(stock_id, company_id) = 1", name="debentures_issuer_check"
        ),
        sa.CheckConstraint(
            "sold >= 0 AND sold <= volume", name="debentures_sold_check"
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "asset_id"],
            ["fixed_income_assets.simulation_id", "fixed_income_assets.id"],
            name="debentures_asset_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "company_id"],
            ["companies.simulation_id", "companies.id"],
            name="debentures_company_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="debentures_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="debentures_pkey"),
        sa.UniqueConstraint("simulation_id", "asset_id", name="debentures_asset_key"),
        sa.UniqueConstraint(
            "simulation_id", "id", name="debentures_simulation_id_id_key"
        ),
    )
    op.create_table(
        "supply_contracts",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("supplier_id", sa.BigInteger(), nullable=False),
        sa.Column("buyer_id", sa.BigInteger(), nullable=False),
        sa.Column("proposed_by_id", sa.BigInteger(), nullable=False),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("units_per_month", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "PROPOSED",
                "ACTIVE",
                "REFUSED",
                "FINISHED",
                "BROKEN",
                name="supply_contract_status",
            ),
            nullable=False,
        ),
        sa.Column("proposed_on", sa.Date(), nullable=False),
        sa.Column("starts_on", sa.Date(), nullable=True),
        sa.Column("ends_on", sa.Date(), nullable=True),
        sa.Column("closed_on", sa.Date(), nullable=True),
        sa.CheckConstraint(
            "(starts_on IS NULL) = (ends_on IS NULL) AND (starts_on IS NULL) = (status IN ('PROPOSED', 'REFUSED'))",
            name="supply_contracts_term_by_status_check",
        ),
        sa.CheckConstraint(
            "price > 0 AND units_per_month > 0", name="supply_contracts_terms_check"
        ),
        sa.CheckConstraint(
            "proposed_by_id IN (supplier_id, buyer_id)",
            name="supply_contracts_proposer_check",
        ),
        sa.CheckConstraint(
            "supplier_id <> buyer_id", name="supply_contracts_sides_check"
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "buyer_id"],
            ["companies.simulation_id", "companies.id"],
            name="supply_contracts_buyer_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "supplier_id"],
            ["companies.simulation_id", "companies.id"],
            name="supply_contracts_supplier_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="supply_contracts_pkey"),
    )
    op.create_index(
        "supply_contracts_simulation_idx",
        "supply_contracts",
        ["simulation_id", "status"],
        unique=False,
    )
    op.create_table(
        "debenture_claims",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("debenture_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("owed", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("applied", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("applied_since", sa.Date(), nullable=False),
        sa.Column("defaulted_on", sa.Date(), nullable=False),
        sa.Column("cash_offer", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("cash_offer_until", sa.Date(), nullable=True),
        sa.Column("settles_on", sa.Date(), nullable=False),
        sa.Column("received", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("tax", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("paid_on", sa.Date(), nullable=True),
        sa.CheckConstraint(
            "(cash_offer IS NULL) = (cash_offer_until IS NULL)",
            name="debenture_claims_offer_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "debenture_id"],
            ["debentures.simulation_id", "debentures.id"],
            name="debenture_claims_debenture_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="debenture_claims_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="debenture_claims_pkey"),
    )
    op.create_index(
        "debenture_claims_simulation_idx",
        "debenture_claims",
        ["simulation_id", "paid_on"],
        unique=False,
    )


def upgrade() -> None:
    for name, value, neighbor in ADDED:
        position = "" if neighbor is None else f" AFTER '{neighbor}'"
        op.execute(f"ALTER TYPE {name} ADD VALUE IF NOT EXISTS '{value}'{position}")
    values = _values("cashflow_event_type")
    for neighbor, events in CASH_EVENTS_AFTER.items():
        position = values.index(neighbor) + 1 if neighbor else len(values)
        values[position:position] = events
    _recreate_cash_types(values, lambda types: types | set(OPERATION_TYPES))
    _recreate_player_kind(
        [*_values("player_kind"), "COMPANY"], ("BANK", "COMPANY", "FUND")
    )

    op.add_column(
        "snapshots",
        sa.Column("equity_company", MONEY, nullable=False, server_default=sa.text("0")),
    )
    _recreate_totals(NEW_EQUITY_PARTS)
    _create_tables()


def _downgrade_cash() -> None:
    """Cada lançamento vira um que o schema antigo tem e que move o caixa do mesmo jeito."""
    checks = dict(_checks("event_cashflow", "cashflow_event_type"))
    # Fora durante a conversão, e de volta para a troca do tipo, que os refaz sem a empresa
    for name in OPERATION_CHECKS:
        op.drop_constraint(name, "event_cashflow", type_="check")
    for value, fallback in CASH_EVENTS.items():
        op.execute(
            f"UPDATE event_cashflow SET event_type = '{fallback}', stock_id = NULL,"
            f" quantity = NULL WHERE event_type::text = '{value}'"
        )
        op.execute(
            f"UPDATE event_cashflow SET covered_type = '{fallback}'"
            f" WHERE covered_type::text = '{value}'"
        )
    for name in OPERATION_CHECKS:
        op.execute(f"ALTER TABLE event_cashflow ADD CONSTRAINT {name} {checks[name]}")
    _recreate_cash_types(
        [value for value in _values("cashflow_event_type") if value not in CASH_EVENTS],
        lambda types: types - set(OPERATION_TYPES),
    )


def downgrade() -> None:
    for table in (
        "stock_grades",
        "debenture_claims",
        "debentures",
        "supply_contracts",
        "company_markets",
        "company_months",
        "company_factories",
        "companies",
    ):
        op.drop_table(table)
    for name in (
        "debenture_kind",
        "supply_contract_status",
        "company_sales_limit",
        "company_sector",
    ):
        op.execute(f"DROP TYPE {name}")
    for table, column in RULES:
        op.execute(
            f"UPDATE {table}"
            f" SET {column} = {column} - 'company_enabled' - 'bot_companies'"
        )

    # A conta da empresa sai, e a ação dela segue como ação comum na carteira de quem a tem
    op.execute("DELETE FROM players WHERE kind::text = 'COMPANY'")
    op.execute(
        "UPDATE stocks SET asset_class = 'STOCK' WHERE asset_class::text = 'COMPANY'"
    )
    op.execute("UPDATE snapshots SET equity_stock = equity_stock + equity_company")
    _recreate_totals(OLD_EQUITY_PARTS)
    op.drop_column("snapshots", "equity_company")

    # A debênture segue como o título antigo com o mesmo imposto
    for value, fallback in (("DEBENTURE", "CDB"), ("INCENTIVIZED_DEBENTURE", "LCI")):
        op.execute(
            f"UPDATE fixed_income_assets SET investment_type = '{fallback}'"
            f" WHERE investment_type::text = '{value}'"
        )
    _recreate_player_kind(
        [value for value in _values("player_kind") if value != "COMPANY"],
        ("BANK", "FUND"),
    )
    _downgrade_cash()

    # As manchetes e as conquistas que o tipo antigo não tem saem
    for name, columns in ADDED_COLUMNS.items():
        removed = [value for type_name, value, _ in ADDED if type_name == name]
        listed = ", ".join(f"'{value}'" for value in removed)
        for table, column in columns:
            op.execute(f"DELETE FROM {table} WHERE {column}::text IN ({listed})")
        kept = [value for value in _values(name) if value not in removed]
        _recreate_type(name, kept, columns)
