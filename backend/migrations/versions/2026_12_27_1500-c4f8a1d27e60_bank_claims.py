"""a quebra de banco: os valores a receber e os tipos do pagamento deles

Revision ID: c4f8a1d27e60
Revises: a7d3f5c2b918
Create Date: 2026-12-27 15:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c4f8a1d27e60"
down_revision: str | Sequence[str] | None = "a7d3f5c2b918"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# (tipo, valor, depois de)
ADDED: tuple[tuple[str, str, str | None], ...] = (
    ("news_type", "BANK_RISK", "BANK_BROKE"),
    ("cashflow_event_type", "BANK_FGC_PAYMENT", None),
    ("cashflow_event_type", "BANK_LIQUIDATION_PAYMENT", None),
    ("fixed_income_event_type", "LIQUIDATION", None),
    ("fixed_income_event_type", "SETTLEMENT", None),
)

MONEY = sa.Numeric(precision=20, scale=6)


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


def upgrade() -> None:
    for name, value, neighbor in ADDED:
        position = "" if neighbor is None else f" AFTER '{neighbor}'"
        op.execute(f"ALTER TYPE {name} ADD VALUE IF NOT EXISTS '{value}'{position}")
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


def downgrade() -> None:
    op.drop_table("bank_claims")
    # Os lançamentos e as manchetes que o tipo antigo não tem saem, e o tipo se refaz sem eles
    removed: dict[str, list[str]] = {}
    for name, value, _ in ADDED:
        removed.setdefault(name, []).append(value)
    for name, columns in (
        ("news_type", [("news", "news_type")]),
        (
            "cashflow_event_type",
            [("event_cashflow", "event_type"), ("event_cashflow", "covered_type")],
        ),
        ("fixed_income_event_type", [("event_fixed_income", "event_type")]),
    ):
        listed = ", ".join(f"'{value}'" for value in removed[name])
        for table, column in columns:
            op.execute(f"DELETE FROM {table} WHERE {column}::text IN ({listed})")
        kept = [
            label
            for label in op.get_bind()
            .execute(
                sa.text(
                    "SELECT enumlabel FROM pg_enum"
                    " WHERE enumtypid = CAST(:name AS regtype) ORDER BY enumsortorder"
                ),
                {"name": name},
            )
            .scalars()
            if label not in removed[name]
        ]
        checks = {table: _checks(table, name) for table, _ in columns}
        for table, constraints in checks.items():
            for check, _ in constraints:
                op.drop_constraint(check, table, type_="check")
        op.execute(f"ALTER TYPE {name} RENAME TO {name}_old")
        labels = ", ".join(f"'{value}'" for value in kept)
        op.execute(f"CREATE TYPE {name} AS ENUM ({labels})")
        for table, column in columns:
            op.execute(
                f"ALTER TABLE {table} ALTER COLUMN {column} TYPE {name}"
                f" USING {column}::text::{name}"
            )
        op.execute(f"DROP TYPE {name}_old")
        for table, constraints in checks.items():
            for check, definition in constraints:
                op.execute(f"ALTER TABLE {table} ADD CONSTRAINT {check} {definition}")
