"""person columns to players

Revision ID: e5b9c4a8d163
Revises: d7f3a2c91b58
Create Date: 2026-12-10 15:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import NamedTuple

import sqlalchemy as sa
from alembic import op

revision: str = "e5b9c4a8d163"
down_revision: str | Sequence[str] | None = "d7f3a2c91b58"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


class Fk(NamedTuple):
    """Uma chave estrangeira: o estado de antes (old_*) e o de depois (new_*)."""

    table: str
    old_name: str
    old_cols: tuple[str, ...]
    old_ref: tuple[str, tuple[str, ...]]
    new_name: str
    new_cols: tuple[str, ...]
    new_ref: tuple[str, tuple[str, ...]]


def _player_fk(table: str, old_col: str, new_col: str, old_name: str, new_name: str):
    return Fk(
        table,
        old_name,
        (old_col,),
        ("users", ("id",)),
        new_name,
        ("simulation_id", new_col),
        ("players", ("simulation_id", "id")),
    )


def _fund_fk(table: str, old_name: str, new_name: str, col: str = "fund_id"):
    return Fk(
        table,
        old_name,
        (col,),
        ("funds", ("id",)),
        new_name,
        ("simulation_id", col),
        ("funds", ("simulation_id", "id")),
    )


# Alvos das chaves compostas: (simulation_id, id) único na tabela pai
PARENT_KEYS = (
    ("fixed_income_asset", "fixed_income_asset_simulation_id_id_key"),
    ("funds", "funds_simulation_id_id_key"),
    ("fund_issuances", "fund_issuances_simulation_id_id_key"),
    ("fund_assemblies", "fund_assemblies_simulation_id_id_key"),
    ("state_companies", "state_companies_simulation_id_id_key"),
)

# Tabelas que ganham simulation_id (vazias: a migration exige zero partidas)
NEW_SIMULATION_ID = (
    "fund_offer_sales",
    "fund_issuances",
    "fund_issuance_rights",
    "fund_assemblies",
    "fund_assembly_votes",
    "fund_comanagers",
    "fund_comanager_events",
    "fund_directed_issuances",
    "state_offer_reservations",
)

# (tabela, nome antigo, nome novo, nullable): colunas de pessoa que viram colunas de jogador
RENAMES = (
    ("strategy_log", "user_id", "player_id", False),
    ("summaries", "user_id", "player_id", True),
    ("chart_drawings", "user_id", "player_id", False),
    ("funds", "founder_user_id", "founder_player_id", False),
    ("funds", "manager_user_id", "manager_player_id", False),
    ("funds", "leave_manager_user_id", "leave_manager_player_id", True),
    ("fund_offer_sales", "buyer_user_id", "buyer_player_id", True),
    ("fund_issuance_rights", "user_id", "player_id", False),
    ("fund_assemblies", "convener_user_id", "convener_player_id", False),
    ("fund_assemblies", "candidate_user_id", "candidate_player_id", True),
    (
        "fund_assemblies",
        "previous_manager_user_id",
        "previous_manager_player_id",
        False,
    ),
    ("fund_assembly_votes", "user_id", "player_id", False),
    ("fund_comanagers", "user_id", "player_id", False),
    ("fund_comanager_events", "user_id", "player_id", False),
    ("fund_directed_issuances", "buyer_user_id", "buyer_player_id", False),
)

# (nome antigo, nome novo)
INDEX_RENAMES = (
    ("strategy_log_user_idx", "strategy_log_player_idx"),
    ("summaries_simulation_user_idx", "summaries_simulation_player_idx"),
)

FKS = (
    Fk(
        "event_fixed_income",
        "event_fixed_income_asset_id_fkey",
        ("asset_id",),
        ("fixed_income_asset", ("id",)),
        "event_fixed_income_asset_fkey",
        ("simulation_id", "asset_id"),
        ("fixed_income_asset", ("simulation_id", "id")),
    ),
    _player_fk(
        "strategy_log",
        "user_id",
        "player_id",
        "strategy_log_user_id_fkey",
        "strategy_log_player_fkey",
    ),
    _fund_fk("strategy_log", "strategy_log_fund_id_fkey", "strategy_log_fund_fkey"),
    _player_fk(
        "summaries",
        "user_id",
        "player_id",
        "summaries_user_id_fkey",
        "summaries_player_fkey",
    ),
    _player_fk(
        "chart_drawings",
        "user_id",
        "player_id",
        "chart_drawings_user_id_fkey",
        "chart_drawings_player_fkey",
    ),
    _player_fk(
        "funds",
        "founder_user_id",
        "founder_player_id",
        "funds_founder_user_id_fkey",
        "funds_founder_player_fkey",
    ),
    _player_fk(
        "funds",
        "manager_user_id",
        "manager_player_id",
        "funds_manager_user_id_fkey",
        "funds_manager_player_fkey",
    ),
    Fk(
        "funds",
        "",
        (),
        ("users", ("id",)),
        "funds_leave_manager_player_fkey",
        ("simulation_id", "leave_manager_player_id"),
        ("players", ("simulation_id", "id")),
    ),
    _fund_fk(
        "fund_offer_sales",
        "fund_offer_sales_fund_id_fkey",
        "fund_offer_sales_fund_fkey",
    ),
    _player_fk(
        "fund_offer_sales",
        "buyer_user_id",
        "buyer_player_id",
        "fund_offer_sales_buyer_user_id_fkey",
        "fund_offer_sales_buyer_player_fkey",
    ),
    Fk(
        "fund_offer_sales",
        "fund_offer_sales_issuance_id_fkey",
        ("issuance_id",),
        ("fund_issuances", ("id",)),
        "fund_offer_sales_issuance_fkey",
        ("simulation_id", "issuance_id"),
        ("fund_issuances", ("simulation_id", "id")),
    ),
    _fund_fk(
        "fund_issuances", "fund_issuances_fund_id_fkey", "fund_issuances_fund_fkey"
    ),
    Fk(
        "fund_issuance_rights",
        "fund_issuance_rights_issuance_id_fkey",
        ("issuance_id",),
        ("fund_issuances", ("id",)),
        "fund_issuance_rights_issuance_fkey",
        ("simulation_id", "issuance_id"),
        ("fund_issuances", ("simulation_id", "id")),
    ),
    _player_fk(
        "fund_issuance_rights",
        "user_id",
        "player_id",
        "fund_issuance_rights_user_id_fkey",
        "fund_issuance_rights_player_fkey",
    ),
    _fund_fk(
        "fund_assemblies", "fund_assemblies_fund_id_fkey", "fund_assemblies_fund_fkey"
    ),
    _player_fk(
        "fund_assemblies",
        "convener_user_id",
        "convener_player_id",
        "fund_assemblies_convener_user_id_fkey",
        "fund_assemblies_convener_player_fkey",
    ),
    _player_fk(
        "fund_assemblies",
        "candidate_user_id",
        "candidate_player_id",
        "fund_assemblies_candidate_user_id_fkey",
        "fund_assemblies_candidate_player_fkey",
    ),
    _player_fk(
        "fund_assemblies",
        "previous_manager_user_id",
        "previous_manager_player_id",
        "fund_assemblies_previous_manager_user_id_fkey",
        "fund_assemblies_previous_manager_player_fkey",
    ),
    Fk(
        "fund_assembly_votes",
        "fund_assembly_votes_assembly_id_fkey",
        ("assembly_id",),
        ("fund_assemblies", ("id",)),
        "fund_assembly_votes_assembly_fkey",
        ("simulation_id", "assembly_id"),
        ("fund_assemblies", ("simulation_id", "id")),
    ),
    _player_fk(
        "fund_assembly_votes",
        "user_id",
        "player_id",
        "fund_assembly_votes_user_id_fkey",
        "fund_assembly_votes_player_fkey",
    ),
    _fund_fk(
        "fund_comanagers", "fund_comanagers_fund_id_fkey", "fund_comanagers_fund_fkey"
    ),
    _player_fk(
        "fund_comanagers",
        "user_id",
        "player_id",
        "fund_comanagers_user_id_fkey",
        "fund_comanagers_player_fkey",
    ),
    _fund_fk(
        "fund_comanager_events",
        "fund_comanager_events_fund_id_fkey",
        "fund_comanager_events_fund_fkey",
    ),
    _player_fk(
        "fund_comanager_events",
        "user_id",
        "player_id",
        "fund_comanager_events_user_id_fkey",
        "fund_comanager_events_player_fkey",
    ),
    _fund_fk(
        "fund_directed_issuances",
        "fund_directed_issuances_fund_id_fkey",
        "fund_directed_issuances_fund_fkey",
    ),
    _player_fk(
        "fund_directed_issuances",
        "buyer_user_id",
        "buyer_player_id",
        "fund_directed_issuances_buyer_user_id_fkey",
        "fund_directed_issuances_buyer_player_fkey",
    ),
    Fk(
        "state_offer_reservations",
        "state_offer_reservations_state_company_id_fkey",
        ("state_company_id",),
        ("state_companies", ("id",)),
        "state_offer_reservations_state_company_fkey",
        ("simulation_id", "state_company_id"),
        ("state_companies", ("simulation_id", "id")),
    ),
    Fk(
        "state_offer_reservations",
        "state_offer_reservations_player_id_fkey",
        ("player_id",),
        ("players", ("id",)),
        "state_offer_reservations_player_fkey",
        ("simulation_id", "player_id"),
        ("players", ("simulation_id", "id")),
    ),
)


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def _create_fk(
    name: str,
    table: str,
    cols: Sequence[str],
    ref: tuple[str, Sequence[str]],
) -> None:
    op.create_foreign_key(
        name,
        table,
        ref[0],
        list(cols),
        list(ref[1]),
        onupdate="CASCADE",
        ondelete="CASCADE",
    )


def upgrade() -> None:
    # Só a estrutura muda: as colunas de pessoa não migram linhas de partidas gravadas
    _require_no_simulations(
        "A migration que troca as colunas de pessoa por colunas de jogador converte "
        "só a estrutura e não migra partidas gravadas: esvazie as partidas antes."
    )
    for fk in FKS:
        if fk.old_name:
            op.drop_constraint(fk.old_name, fk.table, type_="foreignkey")
    for table in NEW_SIMULATION_ID:
        op.add_column(
            table, sa.Column("simulation_id", sa.BigInteger(), nullable=False)
        )
    for table, old, new, nullable in RENAMES:
        op.alter_column(
            table,
            old,
            new_column_name=new,
            type_=sa.BigInteger(),
            existing_type=sa.Integer(),
            existing_nullable=nullable,
        )
    for old, new in INDEX_RENAMES:
        op.execute(sa.text(f"ALTER INDEX {old} RENAME TO {new}"))
    for table, name in PARENT_KEYS:
        op.create_unique_constraint(name, table, ["simulation_id", "id"])
    for fk in FKS:
        _create_fk(fk.new_name, fk.table, fk.new_cols, fk.new_ref)


def downgrade() -> None:
    _require_no_simulations(
        "A volta das colunas de jogador para as de pessoa converte só a estrutura e "
        "não migra partidas gravadas: esvazie as partidas antes."
    )
    for fk in FKS:
        op.drop_constraint(fk.new_name, fk.table, type_="foreignkey")
    for table, name in PARENT_KEYS:
        op.drop_constraint(name, table, type_="unique")
    for old, new in INDEX_RENAMES:
        op.execute(sa.text(f"ALTER INDEX {new} RENAME TO {old}"))
    for table, old, new, nullable in RENAMES:
        op.alter_column(
            table,
            new,
            new_column_name=old,
            type_=sa.Integer(),
            existing_type=sa.BigInteger(),
            existing_nullable=nullable,
        )
    for table in NEW_SIMULATION_ID:
        op.drop_column(table, "simulation_id")
    for fk in FKS:
        if fk.old_name:
            _create_fk(fk.old_name, fk.table, fk.old_cols, fk.old_ref)
