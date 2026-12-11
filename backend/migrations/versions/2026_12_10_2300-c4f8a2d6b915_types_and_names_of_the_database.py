"""types and names of the database

Revision ID: c4f8a2d6b915
Revises: e3b7c1d9a4f6
Create Date: 2026-12-10 23:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "c4f8a2d6b915"
down_revision: str | Sequence[str] | None = "e3b7c1d9a4f6"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Tabelas que passam para o plural; o evento do governo entra na família `event_*`
TABLES = [
    ("fixed_income_asset", "fixed_income_assets"),
    ("fetch_log", "fetch_logs"),
    ("generated_future", "generated_futures"),
    ("preset", "presets"),
    ("stock", "stocks"),
    ("stock_corporate_event", "stock_corporate_events"),
    ("ticker_profile", "ticker_profiles"),
    ("strategy_log", "strategy_logs"),
    ("government_event", "event_government"),
]

# (tabela antiga, nome antigo, nome novo) de cada chave, unicidade e CHECK que carrega o nome da tabela
CONSTRAINTS = [
    ("fetch_log", "fetch_log_pkey", "fetch_logs_pkey"),
    ("fixed_income_asset", "fixed_income_asset_pkey", "fixed_income_assets_pkey"),
    (
        "fixed_income_asset",
        "fixed_income_asset_simulation_id_fkey",
        "fixed_income_assets_simulation_id_fkey",
    ),
    (
        "fixed_income_asset",
        "fixed_income_asset_simulation_id_id_key",
        "fixed_income_assets_simulation_id_id_key",
    ),
    (
        "fixed_income_asset",
        "fixed_income_asset_simulation_uuid_key",
        "fixed_income_assets_simulation_uuid_key",
    ),
    ("generated_future", "generated_future_pkey", "generated_futures_pkey"),
    ("generated_future", "generated_future_single_row", "generated_futures_single_row"),
    ("government_event", "government_event_pkey", "event_government_pkey"),
    (
        "government_event",
        "government_event_simulation_id_fkey",
        "event_government_simulation_id_fkey",
    ),
    ("preset", "preset_pkey", "presets_pkey"),
    ("stock", "stock_pkey", "stocks_pkey"),
    ("stock", "stock_segment_id_fkey", "stocks_segment_id_fkey"),
    ("stock", "stock_simulation_id_fkey", "stocks_simulation_id_fkey"),
    ("stock", "stock_simulation_id_id_key", "stocks_simulation_id_id_key"),
    ("stock", "stock_ticker_key", "stocks_ticker_key"),
    (
        "stock_corporate_event",
        "stock_corporate_event_key",
        "stock_corporate_events_key",
    ),
    (
        "stock_corporate_event",
        "stock_corporate_event_simulation_id_fkey",
        "stock_corporate_events_simulation_id_fkey",
    ),
    (
        "stock_corporate_event",
        "stock_corporate_event_stock_id_fkey",
        "stock_corporate_events_stock_id_fkey",
    ),
    (
        "strategy_log",
        "strategy_log_action_by_kind_check",
        "strategy_logs_action_by_kind_check",
    ),
    ("strategy_log", "strategy_log_asset_fkey", "strategy_logs_asset_fkey"),
    (
        "strategy_log",
        "strategy_log_error_by_kind_check",
        "strategy_logs_error_by_kind_check",
    ),
    ("strategy_log", "strategy_log_fund_fkey", "strategy_logs_fund_fkey"),
    (
        "strategy_log",
        "strategy_log_key_by_kind_check",
        "strategy_logs_key_by_kind_check",
    ),
    ("strategy_log", "strategy_log_loan_fkey", "strategy_logs_loan_fkey"),
    (
        "strategy_log",
        "strategy_log_order_columns_by_kind_check",
        "strategy_logs_order_columns_by_kind_check",
    ),
    (
        "strategy_log",
        "strategy_log_params_by_kind_check",
        "strategy_logs_params_by_kind_check",
    ),
    ("strategy_log", "strategy_log_pkey", "strategy_logs_pkey"),
    ("strategy_log", "strategy_log_player_fkey", "strategy_logs_player_fkey"),
    (
        "strategy_log",
        "strategy_log_quantity_by_kind_check",
        "strategy_logs_quantity_by_kind_check",
    ),
    (
        "strategy_log",
        "strategy_log_simulation_id_fkey",
        "strategy_logs_simulation_id_fkey",
    ),
    (
        "strategy_log",
        "strategy_log_status_by_kind_check",
        "strategy_logs_status_by_kind_check",
    ),
    ("strategy_log", "strategy_log_stock_id_fkey", "strategy_logs_stock_id_fkey"),
    (
        "strategy_log",
        "strategy_log_target_by_action_check",
        "strategy_logs_target_by_action_check",
    ),
    ("ticker_profile", "ticker_profile_pkey", "ticker_profiles_pkey"),
]

# Índices avulsos (os das chaves e unicidades acompanham a constraint)
INDEXES = [
    ("government_event_simulation_id_idx", "event_government_simulation_id_idx"),
    ("preset_name_lower_key", "presets_name_lower_key"),
    (
        "stock_corporate_event_simulation_id_idx",
        "stock_corporate_events_simulation_id_idx",
    ),
    ("strategy_log_order_idx", "strategy_logs_order_idx"),
    ("strategy_log_player_idx", "strategy_logs_player_idx"),
]

SEQUENCES = [
    ("fixed_income_asset_id_seq", "fixed_income_assets_id_seq"),
    ("generated_future_id_seq", "generated_futures_id_seq"),
    ("government_event_id_seq", "event_government_id_seq"),
    ("preset_id_seq", "presets_id_seq"),
    ("stock_id_seq", "stocks_id_seq"),
    ("strategy_log_id_seq", "strategy_logs_id_seq"),
]

# Colunas de quantidade de ativo: oito casas, como a quantidade negociada
QUANTITY_COLUMNS = [
    ("event_cashflow", "quantity"),
    ("state_offer_reservations", "quantity"),
    ("funds", "quotas"),
    ("funds", "maker_quotas"),
    ("funds", "offer_remaining"),
    ("funds", "offer_quotas"),
    ("fund_days", "quotas"),
    ("fund_days", "traded_quantity"),
    ("fund_distributions", "quotas"),
    ("fund_offer_sales", "quotas"),
    ("fund_issuances", "quotas"),
    ("fund_issuance_rights", "rights"),
    ("fund_issuance_rights", "bought"),
    ("fund_buybacks", "quantity"),
    ("fund_buybacks", "bought"),
    ("fund_assemblies", "in_favor_quotas"),
    ("fund_assemblies", "against_quotas"),
    ("fund_assemblies", "abstention_quotas"),
    ("fund_directed_issuances", "quotas"),
]

# Tabelas da partida que não guardam mais o relógio real da gravação (nomes já novos)
CREATED_AT_TABLES = [
    "event_cashflow",
    "event_equity",
    "event_fixed_income",
    "event_credit",
    "event_government",
    "strategy_logs",
    "snapshots",
    "summaries",
    "news",
    "funds",
]

ASSET_CLASSES = ["stock", "fii", "etf", "bdr", "crypto", "fund"]
EQUITY_PARTS = " + ".join(f"equity_{name}" for name in ASSET_CLASSES)
EQUITY_TOTAL = f"{EQUITY_PARTS} + short_value + collateral_cash - margin_loan"
NETWORTH_TOTAL = (
    f"total_cash + {EQUITY_TOTAL} + total_fixed + total_locked - total_debt"
)
SNAPSHOT_PARTS = [
    *(f"equity_{name}" for name in ASSET_CLASSES),
    "short_value",
    "collateral_cash",
    "margin_loan",
]

JSON_NOT_NULL_CHECKS = [
    ("simulations", "result", "simulations_result_not_json_null_check"),
    ("strategy_logs", "params", "strategy_logs_params_not_json_null_check"),
]


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def _rename_names(*, upgrade: bool) -> None:
    """Tabelas, sequências, constraints e índices trocam de nome; `upgrade=False` desfaz."""
    new_of = dict(TABLES)
    for old, new in TABLES:
        source, target = (old, new) if upgrade else (new, old)
        op.execute(f"ALTER TABLE {source} RENAME TO {target}")
    for old_table, old, new in CONSTRAINTS:
        table = new_of[old_table] if upgrade else old_table
        source, target = (old, new) if upgrade else (new, old)
        op.execute(f'ALTER TABLE {table} RENAME CONSTRAINT "{source}" TO "{target}"')
    for old, new in INDEXES:
        source, target = (old, new) if upgrade else (new, old)
        op.execute(f'ALTER INDEX "{source}" RENAME TO "{target}"')
    for old, new in SEQUENCES:
        source, target = (old, new) if upgrade else (new, old)
        op.execute(f'ALTER SEQUENCE "{source}" RENAME TO "{target}"')


def _set_quantity_scale(scale: int) -> None:
    for table, column in QUANTITY_COLUMNS:
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN {column} TYPE numeric(20, {scale})"
        )


def upgrade() -> None:
    _require_no_simulations(
        "A migration dos tipos e nomes do banco converte a estrutura e não migra "
        "partidas gravadas: esvazie as partidas antes."
    )

    _rename_names(upgrade=True)
    op.alter_column("fund_distributions", "data_com", new_column_name="cum_date")
    _set_quantity_scale(8)

    # O snapshot guarda as partes do patrimônio; o banco soma os totais
    op.drop_column("snapshots", "equity_by_class")
    op.drop_column("snapshots", "total_equity")
    op.drop_column("snapshots", "total_networth")
    for column in SNAPSHOT_PARTS:
        op.add_column(
            "snapshots",
            sa.Column(
                column,
                sa.Numeric(precision=20, scale=6),
                server_default=sa.text("0"),
                nullable=False,
            ),
        )
    op.add_column(
        "snapshots",
        sa.Column(
            "total_equity",
            sa.Numeric(precision=20, scale=6),
            sa.Computed(EQUITY_TOTAL, persisted=True),
            nullable=False,
        ),
    )
    op.add_column(
        "snapshots",
        sa.Column(
            "total_networth",
            sa.Numeric(precision=20, scale=6),
            sa.Computed(NETWORTH_TOTAL, persisted=True),
            nullable=False,
        ),
    )

    # O relógio real da gravação não pertence às tabelas da partida
    for table in CREATED_AT_TABLES:
        op.drop_column(table, "created_at")

    # O vazio do JSON é o NULL do SQL: o `null` do JSON não entra
    for table, column, name in JSON_NOT_NULL_CHECKS:
        op.create_check_constraint(name, table, f"jsonb_typeof({column}) <> 'null'")


def downgrade() -> None:
    _require_no_simulations(
        "A volta da migration dos tipos e nomes do banco converte a estrutura e não "
        "migra partidas gravadas: esvazie as partidas antes."
    )

    for table, _column, name in JSON_NOT_NULL_CHECKS:
        op.drop_constraint(name, table, type_="check")

    for table in CREATED_AT_TABLES:
        op.add_column(
            table,
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                server_default=sa.text("now()"),
                nullable=False,
            ),
        )
        op.alter_column(table, "created_at", server_default=None)

    op.drop_column("snapshots", "total_networth")
    op.drop_column("snapshots", "total_equity")
    for column in SNAPSHOT_PARTS:
        op.drop_column("snapshots", column)
    op.add_column(
        "snapshots",
        sa.Column(
            "equity_by_class",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
    )
    op.alter_column("snapshots", "equity_by_class", server_default=None)
    for column in ("total_equity", "total_networth"):
        op.add_column(
            "snapshots",
            sa.Column(
                column,
                sa.Numeric(precision=20, scale=6),
                server_default=sa.text("0"),
                nullable=False,
            ),
        )
        op.alter_column("snapshots", column, server_default=None)

    _set_quantity_scale(6)
    op.alter_column("fund_distributions", "cum_date", new_column_name="data_com")
    _rename_names(upgrade=False)
