"""o banco dos jogadores: os tipos, o patrimônio em ação de banco e as tabelas dele

Revision ID: a7d3f5c2b918
Revises: e6b1a4c97f30
Create Date: 2026-12-26 15:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "a7d3f5c2b918"
down_revision: str | Sequence[str] | None = "e6b1a4c97f30"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Os tipos cujo valor novo só é usado depois desta transação: (tipo, valor, depois de)
ADDED: tuple[tuple[str, str, str | None], ...] = (
    ("asset_class", "BANK", None),
    ("news_type", "BANK_STOCK", "FUND_BROKE"),
    ("news_type", "BANK_BROKE", "BANK_STOCK"),
    ("cashflow_event_type", "BANK_INTEREST_INCOME", None),
    ("cashflow_event_type", "BANK_OPERATING_COST", None),
    ("cashflow_event_type", "BANK_LOAN_GRANTED", None),
    ("cashflow_event_type", "BANK_LOAN_REPAID", None),
    ("cashflow_event_type", "BANK_DEPOSIT_RECEIVED", None),
    ("cashflow_event_type", "BANK_DEPOSIT_PAID", None),
    ("cashflow_event_type", "BANK_TAX", None),
    ("cashflow_event_type", "BANK_DIVIDEND", None),
    ("cashflow_event_type", "BANK_CAPITAL_OUT", None),
    ("cashflow_event_type", "BANK_CAPITAL_IN", None),
)

# O tipo de jogador novo já aparece nos CHECKs desta transação, e o tipo se refaz com
# as chaves e o índice parcial que dependem dele fora durante a troca
PLAYER_KIND_TABLES: tuple[str, ...] = ("players", "ventures", "funds")
SOVEREIGN_FUND_INDEX = "players_sovereign_fund_key"
VENTURES_KIND_CHECK = "ventures_kind_check"

# Onde as regras de partida ficam gravadas: tabela e coluna
RULES: tuple[tuple[str, str], ...] = (
    ("simulations", "rules"),
    ("last_simulation_settings", "settings"),
    ("presets", "config"),
)

OLD_EQUITY_PARTS = (
    "equity_stock + equity_fii + equity_etf + equity_bdr + equity_crypto + equity_fund"
)
NEW_EQUITY_PARTS = f"{OLD_EQUITY_PARTS} + equity_bank"
EQUITY_ADJUSTMENTS = (
    " + short_value + collateral_cash - margin_loan"
    " + derivative_value + derivative_guarantee"
)

# Os valores em dinheiro do fechamento de um mês
MONTH_COLUMNS: tuple[str, ...] = (
    "interest_income",
    "cash_interest",
    "operating_cost",
    "deposit_interest",
    "securities_interest",
    "losses",
    "tax",
    "profit",
    "payout",
    "raised",
    "withdrawn",
    "lent",
    "credit",
    "deposits",
    "securities",
    "equity",
    "cash",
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


def _recreate_player_kind(values: Sequence[str], venture_kinds: Sequence[str]) -> None:
    for table in ("ventures", "funds"):
        op.drop_constraint(f"{table}_player_kind_fkey", table, type_="foreignkey")
    op.drop_index(SOVEREIGN_FUND_INDEX, table_name="players")
    kinds = ", ".join(f"'{value}'" for value in sorted(venture_kinds))
    _recreate_type(
        "player_kind",
        values,
        [(table, "kind") for table in PLAYER_KIND_TABLES],
        {VENTURES_KIND_CHECK: f"CHECK (kind IN ({kinds}))"},
    )
    op.create_index(
        SOVEREIGN_FUND_INDEX,
        "players",
        ["simulation_id"],
        unique=True,
        postgresql_where=sa.text("kind = 'SOVEREIGN_FUND'"),
    )
    for table in ("ventures", "funds"):
        _player_kind_key(table)


def _player_kind_key(table: str) -> None:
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


def _money(name: str) -> sa.Column:
    return sa.Column(name, MONEY, nullable=False, server_default=sa.text("0"))


def _bank_key(name: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint(
        ["simulation_id", "bank_id"],
        ["banks.simulation_id", "banks.id"],
        ondelete="CASCADE",
        onupdate="CASCADE",
        name=name,
    )


def _simulation_key(name: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint(
        ["simulation_id"],
        ["simulations.id"],
        ondelete="CASCADE",
        onupdate="CASCADE",
        name=name,
    )


def _create_banks() -> None:
    op.create_table(
        "banks",
        sa.Column("id", sa.BigInteger(), nullable=False, autoincrement=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "kind",
            postgresql.ENUM(name="player_kind", create_type=False),
            nullable=False,
        ),
        sa.Column("plan", postgresql.JSONB(), nullable=False),
        sa.Column(
            "capture_changed",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("false"),
        ),
        sa.Column("state", postgresql.JSONB(), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id", "id"],
            ["ventures.simulation_id", "ventures.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="banks_venture_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["id", "kind"],
            ["players.id", "players.kind"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="banks_player_kind_fkey",
        ),
        sa.PrimaryKeyConstraint("id", name="banks_pkey"),
        sa.CheckConstraint("kind = 'BANK'", name="banks_kind_check"),
        sa.UniqueConstraint("simulation_id", "id", name="banks_simulation_id_id_key"),
    )
    op.create_table(
        "bank_months",
        sa.Column("bank_id", sa.BigInteger(), nullable=False, autoincrement=False),
        sa.Column("month", sa.Date(), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("closed_on", sa.Date(), nullable=False),
        *(_money(name) for name in MONTH_COLUMNS),
        sa.Column("basel", MONEY),
        _bank_key("bank_months_bank_fkey"),
        sa.PrimaryKeyConstraint("bank_id", "month", name="bank_months_pkey"),
    )
    op.create_table(
        "bank_issuances",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("bank_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "product",
            postgresql.ENUM(
                "DAILY_CDB",
                "TERM_CDB",
                "LCI",
                "LCA",
                name="bank_product",
            ),
            nullable=False,
        ),
        sa.Column("asset_id", sa.BigInteger(), nullable=False),
        sa.Column("issued_on", sa.Date(), nullable=False),
        sa.Column("rate", MONEY, nullable=False),
        sa.Column("volume", MONEY, nullable=False),
        _money("sold"),
        sa.Column("closed_on", sa.Date()),
        _bank_key("bank_issuances_bank_fkey"),
        sa.ForeignKeyConstraint(
            ["simulation_id", "asset_id"],
            ["fixed_income_assets.simulation_id", "fixed_income_assets.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_issuances_asset_fkey",
        ),
        sa.PrimaryKeyConstraint("id", name="bank_issuances_pkey"),
        sa.CheckConstraint("sold >= 0 AND sold <= volume", name="bank_issuances_check"),
    )
    op.create_index(
        "bank_issuances_bank_idx", "bank_issuances", ["simulation_id", "bank_id"]
    )
    op.create_table(
        "bank_markets",
        sa.Column(
            "simulation_id", sa.BigInteger(), nullable=False, autoincrement=False
        ),
        sa.Column("total", MONEY, nullable=False),
        sa.Column("counted", postgresql.JSONB(), nullable=False),
        _simulation_key("bank_markets_simulation_id_fkey"),
        sa.PrimaryKeyConstraint("simulation_id", name="bank_markets_pkey"),
    )


def upgrade() -> None:
    for name, value, neighbor in ADDED:
        position = "" if neighbor is None else f" AFTER '{neighbor}'"
        op.execute(f"ALTER TYPE {name} ADD VALUE IF NOT EXISTS '{value}'{position}")
    _recreate_player_kind([*_values("player_kind"), "BANK"], ("FUND", "BANK"))
    op.add_column("snapshots", _money("equity_bank"))
    _recreate_totals(NEW_EQUITY_PARTS)
    _create_banks()


def downgrade() -> None:
    for table in ("bank_markets", "bank_issuances", "bank_months", "banks"):
        op.drop_table(table)
    op.execute("DROP TYPE bank_product")
    for table, column in RULES:
        op.execute(f"UPDATE {table} SET {column} = {column} - 'bank_enabled'")

    # A conta do banco sai, e a ação dele segue como ação comum na carteira de quem a tem
    op.execute("DELETE FROM players WHERE kind::text = 'BANK'")
    op.execute(
        "UPDATE stocks SET asset_class = 'STOCK' WHERE asset_class::text = 'BANK'"
    )
    _recreate_player_kind(
        [value for value in _values("player_kind") if value != "BANK"], ("FUND",)
    )

    _recreate_totals(OLD_EQUITY_PARTS)
    op.drop_column("snapshots", "equity_bank")

    # As manchetes que o tipo antigo não tem saem
    removed: dict[str, set[str]] = {}
    for name, value, _ in ADDED:
        removed.setdefault(name, set()).add(value)
    op.execute("DELETE FROM news WHERE news_type::text LIKE 'BANK_%'")
    for name, columns in (
        ("asset_class", [("stocks", "asset_class")]),
        ("news_type", [("news", "news_type")]),
        (
            "cashflow_event_type",
            [("event_cashflow", "event_type"), ("event_cashflow", "covered_type")],
        ),
    ):
        kept = [value for value in _values(name) if value not in removed[name]]
        _recreate_type(name, kept, columns)
