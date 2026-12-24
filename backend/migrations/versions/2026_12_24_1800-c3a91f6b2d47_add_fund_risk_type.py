"""tipo de risco e quebra das gestoras

Revision ID: c3a91f6b2d47
Revises: 9146fef108a5
Create Date: 2026-12-24 18:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "c3a91f6b2d47"
down_revision: str | Sequence[str] | None = "9146fef108a5"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RISK_TYPES: tuple[str, ...] = ("CONSERVATIVE", "STOCK", "MULTIMARKET")
# O que a quebra lança e o que a troca de tipo e a quebra noticiam
CASH_EVENTS: tuple[str, ...] = ("FUND_DEBT_ABSORBED", "FUND_CASH_SEIZED")
NEWS_TYPES: tuple[str, ...] = ("FUND_RISK_TYPE_CHANGED", "FUND_BROKE")

OLD_AGENDAS: tuple[str, ...] = ("REPLACE_MANAGER", "FEE_INCREASE", "MERGE")
NEW_AGENDAS: tuple[str, ...] = (*OLD_AGENDAS, "RISK_TYPE_CHANGE")

# Os CHECKs que comparam a pauta: saem antes de o tipo ser refeito e voltam depois
AGENDA_CHECKS: tuple[tuple[str, str], ...] = (
    (
        "fund_assemblies_candidate_by_agenda_check",
        "(candidate_player_id IS NOT NULL) = (agenda = 'REPLACE_MANAGER')",
    ),
    (
        "fund_assemblies_fees_by_agenda_check",
        "num_nonnulls(previous_management_fee, previous_performance_fee, proposed_management_fee, proposed_performance_fee)"
        " = (CASE WHEN agenda = 'FEE_INCREASE' THEN 4 ELSE 0 END)",
    ),
    (
        "fund_assemblies_partner_by_agenda_check",
        "(partner_fund_id IS NOT NULL) = (agenda = 'MERGE')",
    ),
    (
        "fund_assemblies_shortfall_by_agenda_check",
        "merge_shortfall IS NULL OR agenda = 'MERGE'",
    ),
)
RISK_CHECK = "fund_assemblies_risk_types_by_agenda_check"
RISK_CONDITION = (
    "num_nonnulls(previous_risk_type, proposed_risk_type)"
    " = (CASE WHEN agenda = 'RISK_TYPE_CHANGE' THEN 2 ELSE 0 END)"
)


def _risk_type() -> postgresql.ENUM:
    return postgresql.ENUM(*RISK_TYPES, name="fund_risk_type", create_type=False)


def _recreate_type(name: str, values: Sequence[str], table: str, column: str) -> None:
    """Refaz um tipo nativo com os valores dados, na ordem dada; o tipo novo já vale na
    mesma transação, inclusive dentro de um CHECK."""
    op.execute(f"ALTER TYPE {name} RENAME TO {name}_old")
    labels = ", ".join(f"'{value}'" for value in values)
    op.execute(f"CREATE TYPE {name} AS ENUM ({labels})")
    op.execute(
        f"ALTER TABLE {table} ALTER COLUMN {column} TYPE {name}"
        f" USING {column}::text::{name}"
    )
    op.execute(f"DROP TYPE {name}_old")


def _recreate_agendas(values: Sequence[str]) -> None:
    for name, _ in AGENDA_CHECKS:
        op.drop_constraint(name, "fund_assemblies", type_="check")
    _recreate_type("fund_assembly_agenda", values, "fund_assemblies", "agenda")
    for name, condition in AGENDA_CHECKS:
        op.create_check_constraint(name, "fund_assemblies", condition)


def upgrade() -> None:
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
    _recreate_agendas(NEW_AGENDAS)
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
    for value in CASH_EVENTS:
        op.execute(f"ALTER TYPE cashflow_event_type ADD VALUE IF NOT EXISTS '{value}'")
    op.execute("ALTER TYPE credit_event_type ADD VALUE IF NOT EXISTS 'WRITE_OFF'")


def _values_without(name: str, removed: Sequence[str]) -> list[str]:
    values = (
        op.get_bind()
        .execute(sa.text(f"SELECT unnest(enum_range(NULL::{name}))::text"))
        .scalars()
    )
    return [value for value in values if value not in removed]


def _drop_values(
    name: str, removed: Sequence[str], table: str, columns: Sequence[str]
) -> None:
    """Refaz um tipo nativo sem os valores dados, com os CHECKs da tabela que o usa
    fora durante a troca e de volta como estavam."""
    kept = _values_without(name, removed)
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
    labels = ", ".join(f"'{value}'" for value in kept)
    op.execute(f"CREATE TYPE {name} AS ENUM ({labels})")
    for column in columns:
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN {column} TYPE {name}"
            f" USING {column}::text::{name}"
        )
    op.execute(f"DROP TYPE {name}_old")
    for check, definition in checks:
        op.execute(f"ALTER TABLE {table} ADD CONSTRAINT {check} {definition}")


def _drop_break_events() -> None:
    """Os lançamentos da quebra ficam com um tipo que o schema antigo tem e que move o
    caixa do mesmo jeito; a baixa do empréstimo vira quitação."""
    for value, fallback in zip(
        CASH_EVENTS, ("DEBUG_DEPOSIT", "DEBUG_WITHDRAW"), strict=True
    ):
        op.execute(
            f"UPDATE event_cashflow SET event_type = '{fallback}'"
            f" WHERE event_type::text = '{value}'"
        )
    op.execute(
        "UPDATE event_credit SET event_type = 'PAYOFF'"
        " WHERE event_type::text = 'WRITE_OFF'"
    )
    _drop_values(
        "cashflow_event_type",
        CASH_EVENTS,
        "event_cashflow",
        ("event_type", "covered_type"),
    )
    _drop_values("credit_event_type", ("WRITE_OFF",), "event_credit", ("event_type",))


def _drop_news_types() -> None:
    """Refaz o tipo `news_type` sem as manchetes desta revisão, apagando as que saíram."""
    kept = _values_without("news_type", NEWS_TYPES)
    for value in NEWS_TYPES:
        op.execute(f"DELETE FROM news WHERE news_type::text = '{value}'")
    _recreate_type("news_type", kept, "news", "news_type")


def downgrade() -> None:
    _drop_news_types()
    _drop_break_events()
    op.drop_constraint(RISK_CHECK, "fund_assemblies", type_="check")
    for name in ("proposed_risk_type", "previous_risk_type"):
        op.drop_column("fund_assemblies", name)
    # A pauta que o tipo antigo não tem sai com os votos dela
    op.execute("DELETE FROM fund_assemblies WHERE agenda::text = 'RISK_TYPE_CHANGE'")
    _recreate_agendas(OLD_AGENDAS)
    for name in ("month_leverage_costs", "broken_on", "risk_type"):
        op.drop_column("funds", name)
    op.execute("DROP TYPE fund_risk_type")
