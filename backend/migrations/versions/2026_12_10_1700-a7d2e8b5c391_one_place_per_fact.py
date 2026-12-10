"""one place per fact

Revision ID: a7d2e8b5c391
Revises: f6c1a7d3e842
Create Date: 2026-12-10 17:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "a7d2e8b5c391"
down_revision: str | Sequence[str] | None = "f6c1a7d3e842"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Congelados aqui: a migration não muda se o enum do código mudar
GRADES = ("AAA", "AA", "A", "BBB", "BB", "B", "CCC", "D")
CREDIT_KIND = "CREDIT"
SOLD_STATUS = "SOLD"


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def _grade_enum() -> postgresql.ENUM:
    # O tipo já existe no banco (criado com o evento de crédito)
    return postgresql.ENUM(*GRADES, name="credit_grade", create_type=False)


def upgrade() -> None:
    _require_no_simulations(
        "A migration que junta cada fato num lugar só converte a estrutura e não "
        "migra partidas gravadas: esvazie as partidas antes."
    )

    # Empréstimos: os termos saem do evento de contratação para a própria tabela
    op.create_table(
        "loans",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("annual_rate", sa.Numeric(10, 6), nullable=False),
        sa.Column("term_months", sa.Integer(), nullable=False),
        sa.Column("grade", _grade_enum(), nullable=True),
        sa.Column("contracted_on", sa.Date(), nullable=False),
        sa.Column("principal", sa.Numeric(20, 6), nullable=False),
        sa.CheckConstraint(
            f"(grade IS NOT NULL) = (kind = '{CREDIT_KIND}')",
            name="loans_grade_by_kind_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="loans_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="loans_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="loans_pkey"),
        sa.UniqueConstraint("simulation_id", "id", name="loans_simulation_id_id_key"),
    )
    op.create_index(
        "loans_simulation_player_idx", "loans", ["simulation_id", "player_id"]
    )
    op.drop_column("event_credit", "annual_rate")
    op.drop_column("event_credit", "term_months")
    op.drop_column("event_credit", "grade")
    op.create_foreign_key(
        "event_credit_loan_fkey",
        "event_credit",
        "loans",
        ["simulation_id", "loan_id"],
        ["simulation_id", "id"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )

    # Imóveis: o vendido continua na tabela, e o lançamento aponta para o imóvel
    op.add_column("real_estate_properties", sa.Column("sold_on", sa.Date()))
    op.create_unique_constraint(
        "real_estate_properties_simulation_id_id_key",
        "real_estate_properties",
        ["simulation_id", "id"],
    )
    op.create_check_constraint(
        "real_estate_properties_sold_on_by_status_check",
        "real_estate_properties",
        f"(sold_on IS NOT NULL) = (status = '{SOLD_STATUS}')",
    )
    op.add_column("event_cashflow", sa.Column("property_id", sa.BigInteger()))
    op.add_column("event_cashflow", sa.Column("property_rent", sa.Numeric(20, 6)))
    op.add_column("event_cashflow", sa.Column("igpm_rate", sa.Numeric(10, 6)))
    op.create_foreign_key(
        "event_cashflow_property_fkey",
        "event_cashflow",
        "real_estate_properties",
        ["simulation_id", "property_id"],
        ["simulation_id", "id"],
        onupdate="CASCADE",
        ondelete="CASCADE",
    )
    op.create_check_constraint(
        "event_cashflow_property_terms_check",
        "event_cashflow",
        "property_id IS NOT NULL OR (property_rent IS NULL AND igpm_rate IS NULL)",
    )
    op.drop_column("event_cashflow", "property_detail")

    # Emissão: as cotas vendidas são a soma das vendas da emissão
    op.drop_column("fund_issuances", "sold")

    # Registro da estratégia: o nome do título vem do cadastro do título; título e
    # empréstimo ganham cada um a sua coluna e a sua chave
    op.drop_column("strategy_log", "asset_name")
    op.add_column("strategy_log", sa.Column("loan_id", sa.Uuid()))
    op.create_foreign_key(
        "strategy_log_asset_fkey",
        "strategy_log",
        "fixed_income_asset",
        ["simulation_id", "asset_uuid"],
        ["simulation_id", "asset_uuid"],
        ondelete="CASCADE",
        onupdate="CASCADE",
    )
    op.create_foreign_key(
        "strategy_log_loan_fkey",
        "strategy_log",
        "loans",
        ["simulation_id", "loan_id"],
        ["simulation_id", "id"],
        ondelete="CASCADE",
        onupdate="CASCADE",
    )


def downgrade() -> None:
    _require_no_simulations(
        "A volta dos fatos duplicados converte só a estrutura e não migra partidas "
        "gravadas: esvazie as partidas antes."
    )
    op.drop_constraint("strategy_log_loan_fkey", "strategy_log", type_="foreignkey")
    op.drop_constraint("strategy_log_asset_fkey", "strategy_log", type_="foreignkey")
    op.drop_column("strategy_log", "loan_id")
    op.add_column("strategy_log", sa.Column("asset_name", sa.Text()))
    op.add_column(
        "fund_issuances",
        sa.Column(
            "sold", sa.Numeric(20, 6), server_default=sa.text("0"), nullable=False
        ),
    )
    op.alter_column("fund_issuances", "sold", server_default=None)

    op.add_column(
        "event_cashflow",
        sa.Column("property_detail", postgresql.JSONB(astext_type=sa.Text())),
    )
    op.drop_constraint(
        "event_cashflow_property_terms_check", "event_cashflow", type_="check"
    )
    op.drop_constraint(
        "event_cashflow_property_fkey", "event_cashflow", type_="foreignkey"
    )
    op.drop_column("event_cashflow", "igpm_rate")
    op.drop_column("event_cashflow", "property_rent")
    op.drop_column("event_cashflow", "property_id")
    op.drop_constraint(
        "real_estate_properties_sold_on_by_status_check",
        "real_estate_properties",
        type_="check",
    )
    op.drop_constraint(
        "real_estate_properties_simulation_id_id_key",
        "real_estate_properties",
        type_="unique",
    )
    op.drop_column("real_estate_properties", "sold_on")

    op.drop_constraint("event_credit_loan_fkey", "event_credit", type_="foreignkey")
    op.add_column("event_credit", sa.Column("grade", _grade_enum(), nullable=True))
    op.add_column("event_credit", sa.Column("term_months", sa.Integer()))
    op.add_column("event_credit", sa.Column("annual_rate", sa.Numeric(10, 6)))
    op.drop_index("loans_simulation_player_idx", table_name="loans")
    op.drop_table("loans")
