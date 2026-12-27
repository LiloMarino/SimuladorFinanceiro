"""parte comum das entidades de jogador (gestora) nas tabelas `venture*`

Revision ID: e6b1a4c97f30
Revises: c3a9f1d72b84
Create Date: 2026-12-26 14:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "e6b1a4c97f30"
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
        sa.CheckConstraint("kind IN ('FUND')", name="ventures_kind_check"),
        sa.UniqueConstraint(
            "simulation_id", "stock_id", name="ventures_simulation_stock_key"
        ),
        sa.UniqueConstraint(
            "simulation_id", "id", name="ventures_simulation_id_id_key"
        ),
    )


def upgrade() -> None:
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


def downgrade() -> None:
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
