"""schema da 5.4: a parte comum de gestoras e bancos, o banco dos jogadores, a quebra e as ações dele

Revision ID: a8f3c1d96b27
Revises: c3a9f1d72b84
Create Date: 2026-12-28 10:00:00.000000
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "a8f3c1d96b27"
down_revision: str | Sequence[str] | None = "c3a9f1d72b84"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Os tipos nativos que passam a ser da entidade: nome na gestora -> nome comum
ENUMS: tuple[tuple[str, str], ...] = (
    ("fund_issuance_kind", "venture_issuance_kind"),
    ("fund_buyback_state", "venture_buyback_state"),
    ("fund_assembly_status", "venture_assembly_status"),
    ("fund_assembly_agenda", "venture_assembly_agenda"),
)

# As tabelas que passam a ser da entidade, com a coluna `fund_id` -> `venture_id`
TABLES: tuple[tuple[str, str], ...] = (
    ("fund_days", "venture_days"),
    ("fund_offer_sales", "venture_offer_sales"),
    ("fund_issuances", "venture_issuances"),
    ("fund_issuance_rights", "venture_issuance_rights"),
    ("fund_buybacks", "venture_buybacks"),
    ("fund_assemblies", "venture_assemblies"),
    ("fund_assembly_votes", "venture_assembly_votes"),
)

# As chaves que apontam para a gestora e passam a apontar para a entidade, por tabela comum:
# (nome antigo, nome novo, com a partida na chave)
OWNER_KEYS: tuple[tuple[str, str, str, bool], ...] = (
    ("venture_days", "fund_days_fund_id_fkey", "venture_days_venture_id_fkey", False),
    (
        "venture_offer_sales",
        "fund_offer_sales_fund_fkey",
        "venture_offer_sales_venture_fkey",
        True,
    ),
    (
        "venture_issuances",
        "fund_issuances_fund_fkey",
        "venture_issuances_venture_fkey",
        True,
    ),
    (
        "venture_buybacks",
        "fund_buybacks_fund_id_fkey",
        "venture_buybacks_venture_id_fkey",
        False,
    ),
    (
        "venture_assemblies",
        "fund_assemblies_fund_fkey",
        "venture_assemblies_venture_fkey",
        True,
    ),
)

# As demais constraints, que só trocam de nome, por tabela comum
RENAMED: tuple[tuple[str, str], ...] = (
    ("venture_days", "days_pkey"),
    ("venture_offer_sales", "offer_sales_buyer_player_fkey"),
    ("venture_offer_sales", "offer_sales_issuance_fkey"),
    ("venture_offer_sales", "offer_sales_pkey"),
    ("venture_offer_sales", "offer_sales_values_check"),
    ("venture_issuances", "issuances_pkey"),
    ("venture_issuances", "issuances_values_check"),
    ("venture_issuances", "issuances_preference_by_kind_check"),
    ("venture_issuances", "issuances_simulation_id_id_key"),
    ("venture_issuance_rights", "issuance_rights_issuance_fkey"),
    ("venture_issuance_rights", "issuance_rights_player_fkey"),
    ("venture_issuance_rights", "issuance_rights_pkey"),
    ("venture_buybacks", "buybacks_pkey"),
    ("venture_buybacks", "buybacks_values_check"),
    ("venture_assemblies", "assemblies_convener_player_fkey"),
    ("venture_assemblies", "assemblies_candidate_player_fkey"),
    ("venture_assemblies", "assemblies_previous_manager_player_fkey"),
    ("venture_assemblies", "assemblies_pkey"),
    ("venture_assemblies", "assemblies_closed_by_status_check"),
    ("venture_assemblies", "assemblies_score_check"),
    ("venture_assemblies", "assemblies_candidate_by_agenda_check"),
    ("venture_assemblies", "assemblies_simulation_id_id_key"),
    ("venture_assembly_votes", "assembly_votes_assembly_fkey"),
    ("venture_assembly_votes", "assembly_votes_player_fkey"),
    ("venture_assembly_votes", "assembly_votes_pkey"),
)

SEQUENCES: tuple[str, ...] = ("offer_sales", "issuances", "buybacks", "assemblies")

# O que sai de `funds` para a base: (coluna, tipo, aceita nulo, default)
MOVED: tuple[tuple[str, sa.types.TypeEngine, bool, str | None], ...] = (
    ("stock_id", sa.Integer(), False, None),
    ("founder_player_id", sa.BigInteger(), False, None),
    ("manager_player_id", sa.BigInteger(), False, None),
    ("manager_since", sa.Date(), True, None),
    ("quotas", sa.Numeric(20, 8), False, "0"),
    ("maker_quotas", sa.Numeric(20, 8), False, "0"),
    ("maker_cash", sa.Numeric(20, 6), False, "0"),
    ("broken_on", sa.Date(), True, None),
)

# Os campos que só as pautas da gestora têm, na ordem em que a assembleia os guardava
TERMS_COLUMNS: tuple[str, ...] = (
    "previous_management_fee",
    "previous_performance_fee",
    "proposed_management_fee",
    "proposed_performance_fee",
    "previous_risk_type",
    "proposed_risk_type",
    "partner_fund_id",
    "absorbed",
    "merge_shortfall",
)
TERMS_AGENDAS = "agenda IN ('FEE_INCREASE', 'MERGE', 'RISK_TYPE_CHANGE')"

# Cada pauta traz os campos dela e só eles: (sufixo do nome, condição)
AGENDA_CHECKS: tuple[tuple[str, str], ...] = (
    (
        "fees_by_agenda_check",
        "num_nonnulls(previous_management_fee, previous_performance_fee,"
        " proposed_management_fee, proposed_performance_fee)"
        " = (CASE WHEN agenda = 'FEE_INCREASE' THEN 4 ELSE 0 END)",
    ),
    (
        "risk_types_by_agenda_check",
        "num_nonnulls(previous_risk_type, proposed_risk_type)"
        " = (CASE WHEN agenda = 'RISK_TYPE_CHANGE' THEN 2 ELSE 0 END)",
    ),
    (
        "partner_by_agenda_check",
        "(partner_fund_id IS NOT NULL) = (agenda = 'MERGE')",
    ),
    (
        "shortfall_by_agenda_check",
        "merge_shortfall IS NULL OR agenda = 'MERGE'",
    ),
)

# Os tipos cujo valor novo só é usado depois desta transação: (tipo, valor, depois de)
ADDED: tuple[tuple[str, str, str | None], ...] = (
    ("asset_class", "BANK", None),
    ("news_type", "BANK_STOCK", "FUND_BROKE"),
    ("news_type", "BANK_BROKE", "BANK_STOCK"),
    ("news_type", "BANK_RISK", "BANK_BROKE"),
    ("fixed_income_event_type", "LIQUIDATION", None),
    ("fixed_income_event_type", "SETTLEMENT", None),
    ("achievement_code", "first_time_banker", None),
    ("achievement_code", "too_big_to_break", None),
    ("achievement_code", "stress_test", None),
    ("achievement_code", "air_bag", None),
    ("achievement_code", "winning_ticket", None),
    ("achievement_code", "drip_drip", None),
    ("achievement_code", "turned_to_dust", None),
    ("achievement_code", "laplace_demon", None),
)

# As colunas dos tipos de `ADDED`
ADDED_COLUMNS: dict[str, tuple[tuple[str, str], ...]] = {
    "asset_class": (("stocks", "asset_class"),),
    "news_type": (("news", "news_type"),),
    "fixed_income_event_type": (("event_fixed_income", "event_type"),),
    "achievement_code": (("achievements", "code"), ("achievement_progress", "code")),
}

# Os lançamentos novos, pelo vizinho que os antecede no tipo (None = no fim), cada um com o
# lançamento sem ativo que move o caixa do mesmo jeito, usado na descida
CASH_EVENTS_AFTER: dict[str | None, dict[str, str]] = {
    "FUND_BUYBACK": {
        "BANK_OFFER_PROCEEDS": "DEBUG_DEPOSIT",
        "BANK_MAKER_SUBSCRIPTION": "DEBUG_DEPOSIT",
        "BANK_SUBSCRIPTION": "DEBUG_WITHDRAW",
        "BANK_BUYBACK": "DEBUG_WITHDRAW",
    },
    None: {
        "BANK_INTEREST_INCOME": "DEBUG_DEPOSIT",
        "BANK_OPERATING_COST": "DEBUG_WITHDRAW",
        "BANK_LOAN_GRANTED": "DEBUG_WITHDRAW",
        "BANK_LOAN_REPAID": "DEBUG_DEPOSIT",
        "BANK_DEPOSIT_RECEIVED": "DEBUG_DEPOSIT",
        "BANK_DEPOSIT_PAID": "DEBUG_WITHDRAW",
        "BANK_TAX": "DEBUG_WITHDRAW",
        "BANK_DIVIDEND": "DEBUG_WITHDRAW",
        "BANK_CAPITAL_OUT": "DEBUG_WITHDRAW",
        "BANK_CAPITAL_IN": "DEBUG_DEPOSIT",
        "BANK_FGC_PAYMENT": "DEBUG_DEPOSIT",
        "BANK_LIQUIDATION_PAYMENT": "DEBUG_DEPOSIT",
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

# Os lançamentos novos que são a perna de uma operação com o papel do banco, e os CHECKs do
# extrato que listam essas pernas, com a coluna que cada um exige
OPERATION_TYPES: tuple[str, ...] = ("BANK_SUBSCRIPTION", "BANK_BUYBACK")
OPERATION_CHECKS: dict[str, str] = {
    "event_cashflow_stock_by_type_check": "stock_id",
    "event_cashflow_quantity_by_type_check": "quantity",
}
CASH_LABEL = r"'(\w+)'::cashflow_event_type"

# O tipo de jogador novo já aparece nos CHECKs desta transação, e o tipo se refaz com
# a chave e o índice parcial que dependem dele fora durante a troca
PLAYER_KIND_TABLES: tuple[str, ...] = ("players", "funds")
SOVEREIGN_FUND_INDEX = "players_sovereign_fund_key"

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


def _recreate_player_kind(values: Sequence[str]) -> None:
    op.drop_constraint("funds_player_kind_fkey", "funds", type_="foreignkey")
    op.drop_index(SOVEREIGN_FUND_INDEX, table_name="players")
    _recreate_type(
        "player_kind", values, [(table, "kind") for table in PLAYER_KIND_TABLES]
    )
    op.create_index(
        SOVEREIGN_FUND_INDEX,
        "players",
        ["simulation_id"],
        unique=True,
        postgresql_where=sa.text("kind = 'SOVEREIGN_FUND'"),
    )
    op.create_foreign_key(
        "funds_player_kind_fkey",
        "funds",
        "players",
        ["id", "kind"],
        ["id", "kind"],
        ondelete="CASCADE",
        onupdate="CASCADE",
    )


def _player_kind() -> postgresql.ENUM:
    return postgresql.ENUM(name="player_kind", create_type=False)


def _risk_type() -> postgresql.ENUM:
    return postgresql.ENUM(name="fund_risk_type", create_type=False)


def _terms_columns() -> list[sa.Column]:
    return [
        sa.Column("previous_management_fee", sa.Numeric(8, 6)),
        sa.Column("previous_performance_fee", sa.Numeric(8, 6)),
        sa.Column("proposed_management_fee", sa.Numeric(8, 6)),
        sa.Column("proposed_performance_fee", sa.Numeric(8, 6)),
        sa.Column("previous_risk_type", _risk_type()),
        sa.Column("proposed_risk_type", _risk_type()),
        sa.Column("partner_fund_id", sa.BigInteger()),
        sa.Column(
            "absorbed", sa.Boolean(), nullable=False, server_default=sa.text("false")
        ),
        sa.Column("merge_shortfall", sa.Numeric(20, 6)),
    ]


def _rename_constraint(table: str, old: str, new: str) -> None:
    op.execute(f"ALTER TABLE {table} RENAME CONSTRAINT {old} TO {new}")


def _player_key(table: str, name: str, column: str) -> None:
    op.create_foreign_key(
        name,
        table,
        "players",
        ["simulation_id", column],
        ["simulation_id", "id"],
        ondelete="CASCADE",
        onupdate="CASCADE",
    )


def _owner_key(table: str, name: str, column: str, target: str, scoped: bool) -> None:
    op.create_foreign_key(
        name,
        table,
        target,
        ["simulation_id", column] if scoped else [column],
        ["simulation_id", "id"] if scoped else ["id"],
        ondelete="CASCADE",
        onupdate="CASCADE",
    )


def _create_ventures() -> None:
    op.create_table(
        "ventures",
        sa.Column("id", sa.BigInteger(), nullable=False, autoincrement=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("kind", _player_kind(), nullable=False),
        *(
            sa.Column(
                name,
                type_,
                nullable=nullable,
                server_default=None if default is None else sa.text(default),
            )
            for name, type_, nullable, default in MOVED
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="ventures_simulation_id_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "stock_id"],
            ["stocks.simulation_id", "stocks.id"],
            onupdate="CASCADE",
            name="ventures_stock_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="ventures_player_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["id", "kind"],
            ["players.id", "players.kind"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="ventures_player_kind_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "founder_player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="ventures_founder_player_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "manager_player_id"],
            ["players.simulation_id", "players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="ventures_manager_player_fkey",
        ),
        sa.PrimaryKeyConstraint("id", name="ventures_pkey"),
        sa.CheckConstraint(
            "quotas >= 0 AND maker_quotas >= 0", name="ventures_balances_check"
        ),
        sa.CheckConstraint("kind IN ('BANK', 'FUND')", name="ventures_kind_check"),
        sa.UniqueConstraint(
            "simulation_id", "stock_id", name="ventures_simulation_stock_key"
        ),
        sa.UniqueConstraint(
            "simulation_id", "id", name="ventures_simulation_id_id_key"
        ),
    )


def _split_funds() -> None:
    for old, new in ENUMS:
        op.execute(f"ALTER TYPE {old} RENAME TO {new}")

    # A base nasce das gestoras que existem, e `funds` fica com o que é só dela
    _create_ventures()
    columns = ", ".join(["id", "simulation_id", "kind", *(c[0] for c in MOVED)])
    op.execute(f"INSERT INTO ventures ({columns}) SELECT {columns} FROM funds")
    for name in (
        "funds_simulation_id_fkey",
        "funds_stock_fkey",
        "funds_player_fkey",
        "funds_founder_player_fkey",
        "funds_manager_player_fkey",
    ):
        op.drop_constraint(name, "funds", type_="foreignkey")
    op.drop_constraint("funds_simulation_stock_key", "funds", type_="unique")
    op.drop_constraint("funds_balances_check", "funds", type_="check")
    for name, _, _, _ in MOVED:
        op.drop_column("funds", name)
    _owner_key("funds", "funds_venture_fkey", "id", "ventures", scoped=True)
    op.create_check_constraint(
        "funds_balances_check",
        "funds",
        "management_fee_payable >= 0 AND performance_fee_payable >= 0",
    )

    # O histórico da gestora é o da entidade
    op.drop_constraint(
        "fund_assemblies_partner_fund_fkey", "fund_assemblies", type_="foreignkey"
    )
    for suffix, _ in AGENDA_CHECKS:
        op.drop_constraint(
            f"fund_assemblies_{suffix}", "fund_assemblies", type_="check"
        )
    for old, new in TABLES:
        op.rename_table(old, new)
    for table, _, _, _ in OWNER_KEYS:
        op.alter_column(table, "fund_id", new_column_name="venture_id")
    for table, old, new, scoped in OWNER_KEYS:
        op.drop_constraint(old, table, type_="foreignkey")
        _owner_key(table, new, "venture_id", "ventures", scoped)
    for table, suffix in RENAMED:
        _rename_constraint(table, f"fund_{suffix}", f"venture_{suffix}")
    op.execute(
        "ALTER INDEX fund_issuances_opening_key RENAME TO venture_issuances_opening_key"
    )
    for name in SEQUENCES:
        op.execute(f"ALTER SEQUENCE fund_{name}_id_seq RENAME TO venture_{name}_id_seq")
    op.alter_column("venture_days", "fee_payable", new_column_name="payable")

    # O que só as pautas da gestora levam a votação sai para a tabela dela
    op.create_unique_constraint(
        "venture_assemblies_simulation_id_id_agenda_key",
        "venture_assemblies",
        ["simulation_id", "id", "agenda"],
    )
    op.create_table(
        "fund_assembly_terms",
        sa.Column("assembly_id", sa.BigInteger(), nullable=False, autoincrement=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "agenda",
            postgresql.ENUM(name="venture_assembly_agenda", create_type=False),
            nullable=False,
        ),
        *_terms_columns(),
        sa.ForeignKeyConstraint(
            ["simulation_id", "assembly_id", "agenda"],
            [
                "venture_assemblies.simulation_id",
                "venture_assemblies.id",
                "venture_assemblies.agenda",
            ],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="fund_assembly_terms_assembly_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "partner_fund_id"],
            ["funds.simulation_id", "funds.id"],
            onupdate="CASCADE",
            name="fund_assembly_terms_partner_fund_fkey",
        ),
        sa.PrimaryKeyConstraint("assembly_id", name="fund_assembly_terms_pkey"),
        sa.CheckConstraint(TERMS_AGENDAS, name="fund_assembly_terms_agenda_check"),
        *(
            sa.CheckConstraint(condition, name=f"fund_assembly_terms_{suffix}")
            for suffix, condition in AGENDA_CHECKS
        ),
    )
    terms = ", ".join(TERMS_COLUMNS)
    op.execute(
        f"INSERT INTO fund_assembly_terms (assembly_id, simulation_id, agenda, {terms})"
        f" SELECT id, simulation_id, agenda, {terms} FROM venture_assemblies"
        f" WHERE {TERMS_AGENDAS}"
    )
    for name in TERMS_COLUMNS:
        op.drop_column("venture_assemblies", name)


def _join_funds() -> None:
    for column in _terms_columns():
        op.add_column("venture_assemblies", column)
    assignments = ", ".join(f"{name} = t.{name}" for name in TERMS_COLUMNS)
    op.execute(
        f"UPDATE venture_assemblies a SET {assignments}"
        " FROM fund_assembly_terms t WHERE t.assembly_id = a.id"
    )
    op.drop_table("fund_assembly_terms")
    op.drop_constraint(
        "venture_assemblies_simulation_id_id_agenda_key",
        "venture_assemblies",
        type_="unique",
    )

    op.alter_column("venture_days", "payable", new_column_name="fee_payable")
    for name in SEQUENCES:
        op.execute(f"ALTER SEQUENCE venture_{name}_id_seq RENAME TO fund_{name}_id_seq")
    op.execute(
        "ALTER INDEX venture_issuances_opening_key RENAME TO fund_issuances_opening_key"
    )
    for table, suffix in RENAMED:
        _rename_constraint(table, f"venture_{suffix}", f"fund_{suffix}")
    for table, _, new, _ in OWNER_KEYS:
        op.drop_constraint(new, table, type_="foreignkey")
    for table, _, _, _ in OWNER_KEYS:
        op.alter_column(table, "venture_id", new_column_name="fund_id")
    for old, new in TABLES:
        op.rename_table(new, old)
    renamed = dict((new, old) for old, new in TABLES)
    for table, old, _, scoped in OWNER_KEYS:
        _owner_key(renamed[table], old, "fund_id", "funds", scoped)
    op.create_foreign_key(
        "fund_assemblies_partner_fund_fkey",
        "fund_assemblies",
        "funds",
        ["simulation_id", "partner_fund_id"],
        ["simulation_id", "id"],
        onupdate="CASCADE",
    )
    for suffix, condition in AGENDA_CHECKS:
        op.create_check_constraint(
            f"fund_assemblies_{suffix}", "fund_assemblies", condition
        )

    # `funds` volta a guardar o que estava na base
    op.drop_constraint("funds_balances_check", "funds", type_="check")
    op.drop_constraint("funds_venture_fkey", "funds", type_="foreignkey")
    for name, type_, _, default in MOVED:
        op.add_column(
            "funds",
            sa.Column(
                name,
                type_,
                nullable=True,
                server_default=None if default is None else sa.text(default),
            ),
        )
    assignments = ", ".join(f"{name} = v.{name}" for name, _, _, _ in MOVED)
    op.execute(f"UPDATE funds f SET {assignments} FROM ventures v WHERE v.id = f.id")
    for name, _, nullable, _ in MOVED:
        if not nullable:
            op.alter_column("funds", name, nullable=False)
    op.create_foreign_key(
        "funds_simulation_id_fkey",
        "funds",
        "simulations",
        ["simulation_id"],
        ["id"],
        ondelete="CASCADE",
        onupdate="CASCADE",
    )
    op.create_foreign_key(
        "funds_stock_fkey",
        "funds",
        "stocks",
        ["simulation_id", "stock_id"],
        ["simulation_id", "id"],
        onupdate="CASCADE",
    )
    _player_key("funds", "funds_player_fkey", "id")
    _player_key("funds", "funds_founder_player_fkey", "founder_player_id")
    _player_key("funds", "funds_manager_player_fkey", "manager_player_id")
    op.create_unique_constraint(
        "funds_simulation_stock_key", "funds", ["simulation_id", "stock_id"]
    )
    op.create_check_constraint(
        "funds_balances_check",
        "funds",
        "quotas >= 0 AND maker_quotas >= 0"
        " AND management_fee_payable >= 0 AND performance_fee_payable >= 0",
    )
    op.drop_table("ventures")

    for old, new in ENUMS:
        op.execute(f"ALTER TYPE {new} RENAME TO {old}")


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
        sa.Column("overdue", MONEY),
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


def _create_claims() -> None:
    op.create_table(
        "bank_claims",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("bank_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("asset_id", sa.BigInteger(), nullable=False),
        sa.Column("value", MONEY, nullable=False, server_default=sa.text("0")),
        sa.Column("applied", MONEY, nullable=False, server_default=sa.text("0")),
        sa.Column("applied_since", sa.Date(), nullable=False),
        sa.Column("covered", MONEY, nullable=False, server_default=sa.text("0")),
        sa.Column("broken_on", sa.Date(), nullable=False),
        sa.Column("payday", sa.Date(), nullable=False),
        sa.Column("received", MONEY),
        sa.Column("tax", MONEY),
        sa.Column("paid_on", sa.Date()),
        sa.ForeignKeyConstraint(
            ["simulation_id", "bank_id"],
            ["banks.simulation_id", "banks.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_claims_bank_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["player_id"],
            ["players.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_claims_player_id_fkey",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "asset_id"],
            ["fixed_income_assets.simulation_id", "fixed_income_assets.id"],
            ondelete="CASCADE",
            onupdate="CASCADE",
            name="bank_claims_asset_fkey",
        ),
        sa.PrimaryKeyConstraint("id", name="bank_claims_pkey"),
        sa.CheckConstraint(
            "covered >= 0 AND covered <= value", name="bank_claims_covered_check"
        ),
    )
    op.create_index(
        "bank_claims_simulation_idx", "bank_claims", ["simulation_id", "paid_on"]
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
    _recreate_player_kind([*_values("player_kind"), "BANK"])

    _split_funds()
    op.add_column("snapshots", _money("equity_bank"))
    _recreate_totals(NEW_EQUITY_PARTS)
    _create_banks()
    _create_claims()


def _downgrade_cash() -> None:
    """Cada lançamento vira um que o schema antigo tem e que move o caixa do mesmo jeito."""
    checks = dict(_checks("event_cashflow", "cashflow_event_type"))
    # Fora durante a conversão, e de volta para a troca do tipo, que os refaz sem o banco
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
        "bank_claims",
        "bank_markets",
        "bank_issuances",
        "bank_months",
        "banks",
    ):
        op.drop_table(table)
    op.execute("DROP TYPE bank_product")
    for table, column in RULES:
        op.execute(
            f"UPDATE {table} SET {column} = {column} - 'bank_enabled' - 'bot_banks'"
        )

    # A conta do banco sai, e a ação dele segue como ação comum na carteira de quem a tem
    op.execute("DELETE FROM players WHERE kind::text = 'BANK'")
    op.execute(
        "UPDATE stocks SET asset_class = 'STOCK' WHERE asset_class::text = 'BANK'"
    )
    op.execute("UPDATE snapshots SET equity_stock = equity_stock + equity_bank")
    _recreate_totals(OLD_EQUITY_PARTS)
    op.drop_column("snapshots", "equity_bank")

    _join_funds()
    _recreate_player_kind(
        [value for value in _values("player_kind") if value != "BANK"]
    )
    _downgrade_cash()

    # As manchetes, os lançamentos e as conquistas que o tipo antigo não tem saem
    for name, columns in ADDED_COLUMNS.items():
        removed = [value for type_name, value, _ in ADDED if type_name == name]
        listed = ", ".join(f"'{value}'" for value in removed)
        for table, column in columns:
            op.execute(f"DELETE FROM {table} WHERE {column}::text IN ({listed})")
        kept = [value for value in _values(name) if value not in removed]
        _recreate_type(name, kept, columns)
