"""expansão vida e profissão e o 13º salário

Revision ID: 1325437de101
Revises: c3a91f6b2d47
Create Date: 2026-12-25 10:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "1325437de101"
down_revision: str | Sequence[str] | None = "c3a91f6b2d47"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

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
    "fund_investor_pool_enabled",
    "first_election",
    "computer_difficulty",
    "poll_margin",
    "initial_account",
    "selic_control",
    "government_intensity",
)
INCOME_GAME = "'FINANCIAL_INDEPENDENCE'"


def _life_enabled(column: str) -> str:
    """Só quem joga o viver de renda tinha salário e despesa."""
    return f"jsonb_build_object('life_enabled', coalesce({column} ->> 'game_type' = {INCOME_GAME}, false))"


def upgrade() -> None:
    op.execute(
        "ALTER TYPE cashflow_event_type ADD VALUE IF NOT EXISTS 'THIRTEENTH_SALARY'"
        " AFTER 'SALARY'"
    )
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


def _drop_thirteenth_salary() -> None:
    """Os 13º já pagos viram salário, e o tipo é refeito sem o valor, com os CHECKs
    da tabela fora durante a troca e de volta como estavam."""
    op.execute(
        "UPDATE event_cashflow SET event_type = 'SALARY'"
        " WHERE event_type::text = 'THIRTEENTH_SALARY'"
    )
    bind = op.get_bind()
    values = bind.execute(
        sa.text("SELECT unnest(enum_range(NULL::cashflow_event_type))::text")
    ).scalars()
    labels = ", ".join(f"'{value}'" for value in values if value != "THIRTEENTH_SALARY")
    checks = bind.execute(
        sa.text(
            "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint"
            " WHERE conrelid = 'event_cashflow'::regclass AND contype = 'c'"
        )
    ).all()
    for check, _ in checks:
        op.drop_constraint(check, "event_cashflow", type_="check")
    op.execute("ALTER TYPE cashflow_event_type RENAME TO cashflow_event_type_old")
    op.execute(f"CREATE TYPE cashflow_event_type AS ENUM ({labels})")
    for column in ("event_type", "covered_type"):
        op.execute(
            f"ALTER TABLE event_cashflow ALTER COLUMN {column} TYPE cashflow_event_type"
            f" USING {column}::text::cashflow_event_type"
        )
    op.execute("DROP TYPE cashflow_event_type_old")
    for check, definition in checks:
        op.execute(f"ALTER TABLE event_cashflow ADD CONSTRAINT {check} {definition}")


def downgrade() -> None:
    _drop_thirteenth_salary()
    for table, column in RULES:
        op.execute(f"UPDATE {table} SET {column} = {column} - 'life_enabled'")
