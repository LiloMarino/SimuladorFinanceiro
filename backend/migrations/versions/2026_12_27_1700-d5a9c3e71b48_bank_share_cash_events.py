"""os lançamentos das ações de banco no extrato

Revision ID: d5a9c3e71b48
Revises: f4b8c1d7a2e6
Create Date: 2026-12-27 17:00:00.000000
"""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "d5a9c3e71b48"
down_revision: str | Sequence[str] | None = "f4b8c1d7a2e6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Na ordem em que entram no tipo `cashflow_event_type`, depois de FUND_BUYBACK
NEW_TYPES: tuple[str, ...] = (
    "BANK_OFFER_PROCEEDS",
    "BANK_MAKER_SUBSCRIPTION",
    "BANK_SUBSCRIPTION",
    "BANK_BUYBACK",
)
NEIGHBOR = "FUND_BUYBACK"

# Um rótulo do tipo dentro da definição de um CHECK
LABEL = r"'(\w+)'::cashflow_event_type"

# As colunas com o tipo `cashflow_event_type`
COLUMNS: tuple[tuple[str, str], ...] = (
    ("event_cashflow", "event_type"),
    ("event_cashflow", "covered_type"),
)

# Os novos que são a perna de uma operação com o papel do banco
OPERATION_TYPES: tuple[str, ...] = ("BANK_SUBSCRIPTION", "BANK_BUYBACK")

# Os CHECKs do extrato que listam as pernas de operação, e a coluna que cada um exige
CHECKS: dict[str, str] = {
    "event_cashflow_stock_by_type_check": "stock_id",
    "event_cashflow_quantity_by_type_check": "quantity",
}


def _values() -> list[str]:
    """Os valores do tipo pelo catálogo, que os lê mesmo quando entraram na mesma transação."""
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


def _definitions() -> list[tuple[str, str]]:
    """Os CHECKs do extrato que citam o tipo, como o banco de dados os escreve."""
    return [
        (name, definition)
        for name, definition in op.get_bind().execute(
            sa.text(
                "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint"
                " WHERE conrelid = CAST('event_cashflow' AS regclass) AND contype = 'c'"
            )
        )
        if "::cashflow_event_type" in definition
    ]


def _replaced(
    checks: Sequence[tuple[str, str]], change: Callable[[set[str]], set[str]]
) -> dict[str, str]:
    """Os CHECKs das pernas de operação com a lista de lançamentos passada por `change`."""
    return {
        name: (
            f"CHECK (({CHECKS[name]} IS NOT NULL) = (event_type IN"
            f" ({_labels(sorted(change(set(re.findall(LABEL, definition)))))})))"
        )
        for name, definition in checks
        if name in CHECKS
    }


def _labels(values: Sequence[str]) -> str:
    return ", ".join(f"'{value}'" for value in values)


def _recreate_type(
    values: Sequence[str],
    checks: Sequence[tuple[str, str]],
    replaced: dict[str, str],
) -> None:
    """Refaz o tipo com os valores dados, na ordem dada, com os CHECKs que o citam fora
    durante a troca: voltam como estavam, ou com a condição de `replaced`. O tipo novo já
    vale na mesma transação, inclusive dentro de um CHECK."""
    for name, _ in checks:
        op.drop_constraint(name, "event_cashflow", type_="check")
    op.execute("ALTER TYPE cashflow_event_type RENAME TO cashflow_event_type_old")
    op.execute(f"CREATE TYPE cashflow_event_type AS ENUM ({_labels(values)})")
    for table, column in COLUMNS:
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN {column} TYPE cashflow_event_type"
            f" USING {column}::text::cashflow_event_type"
        )
    op.execute("DROP TYPE cashflow_event_type_old")
    for name, original in checks:
        definition = replaced.get(name, original)
        op.execute(f"ALTER TABLE event_cashflow ADD CONSTRAINT {name} {definition}")


def upgrade() -> None:
    values = [value for value in _values() if value not in NEW_TYPES]
    position = values.index(NEIGHBOR) + 1
    values[position:position] = NEW_TYPES
    checks = _definitions()
    _recreate_type(
        values, checks, _replaced(checks, lambda types: types | set(OPERATION_TYPES))
    )


def downgrade() -> None:
    op.execute(
        f"DELETE FROM event_cashflow WHERE event_type::text IN ({_labels(NEW_TYPES)})"
    )
    checks = _definitions()
    _recreate_type(
        [value for value in _values() if value not in NEW_TYPES],
        checks,
        _replaced(checks, lambda types: types - set(OPERATION_TYPES)),
    )
