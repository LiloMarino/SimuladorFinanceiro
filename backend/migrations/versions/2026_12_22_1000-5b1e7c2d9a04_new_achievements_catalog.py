"""catalogo novo de conquistas

Revision ID: 5b1e7c2d9a04
Revises: 9390a12cb641
Create Date: 2026-12-22 10:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "5b1e7c2d9a04"
down_revision: str | Sequence[str] | None = "9390a12cb641"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Os códigos do tipo `achievement_code`, na ordem em que o tipo os guarda
OLD_CODES: tuple[str, ...] = (
    "first_buy",
    "first_fixed_income",
    "first_sale",
    "hands_on",
    "first_candle_read",
    "doubled_capital",
    "networth_100k",
    "networth_1m",
    "networth_1b",
    "many_baskets",
    "every_sector",
    "outperformed_storm",
    "cold_blood",
    "bought_the_dip",
    "above_cdi",
    "beat_ibov_year",
    "candle_reader",
    "within_exemption",
    "day_trader",
    "moved_the_market",
    "first_win",
    "full_room",
    "finished_match",
    "goal_race_win",
    "financial_independence",
    "no_crutches",
    "winning_team",
    "beyond_the_horizon",
    "ace_score",
    "monk_patience",
    "punctual",
    "empty_cash",
)

NEW_CODES: tuple[str, ...] = (
    "first_buy",
    "first_fixed_income",
    "first_sale",
    "hands_on",
    "first_candle_read",
    "doubled_capital",
    "networth_100k",
    "networth_1m",
    "networth_1b",
    "many_baskets",
    "every_sector",
    "outperformed_storm",
    "cold_blood",
    "bought_the_dip",
    "above_cdi",
    "beat_ibov_year",
    "candle_reader",
    "within_exemption",
    "day_trader",
    "moved_the_market",
    "first_win",
    "full_room",
    "finished_match",
    "goal_race_win",
    "financial_independence",
    "no_crutches",
    "winning_team",
    "beyond_the_horizon",
    "ace_score",
    "monk_patience",
    "empty_cash",
    "fisherman",
    "seat_belt",
    "elon_musk",
    "stonks",
    "wolf_of_wall_street",
    "barsi_disciple",
    "oracle_of_omaha",
    "clairvoyant",
    "big_short",
    "rock_bottom_comeback",
    "clean_record",
    "slow_and_steady",
    "excellency",
    "re_elected",
    "own_party",
    "steamroller",
    "promises_kept",
    "nine_lives",
    "hated_by_all",
    "house_of_cards",
    "beloved_by_people",
    "garage_fund",
    "fan_club",
    "faria_limer",
    "too_big_to_fail",
    "high_demand",
    "fund_merger",
    "mutiny",
    "barbarians_at_the_gate",
    "chameleon",
    "call_me_doctor",
    "signed_card",
    "margin_call",
    "living_on_the_edge",
    "nepo_baby",
    "archimedes",
    "on_the_tightrope",
    "deep_in_debt",
    "rags_to_riches",
    "work_while_they_sleep",
    "long_and_prosperous",
    "sound_of_cannons",
    "street_owner",
    "house_silver",
    "blessed_inheritance",
    "did_the_homework",
    "crown_jewel",
    "kings_friend",
    "taking_a_cut",
    "unicorn",
    "value_your_work",
    "over_and_out",
    "employee_of_the_month",
)

# As tabelas que guardam o código da conquista
TABLES: tuple[str, ...] = ("achievements", "achievement_progress")


def _recreate_type(codes: tuple[str, ...]) -> None:
    """Refaz o tipo `achievement_code` com os códigos dados, na ordem dada."""
    op.execute("ALTER TYPE achievement_code RENAME TO achievement_code_old")
    labels = ", ".join(f"'{code}'" for code in codes)
    op.execute(f"CREATE TYPE achievement_code AS ENUM ({labels})")
    for table in TABLES:
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN code TYPE achievement_code"
            " USING code::text::achievement_code"
        )
    op.execute("DROP TYPE achievement_code_old")


def _delete_codes_outside(codes: tuple[str, ...]) -> None:
    labels = ", ".join(f"'{code}'" for code in codes)
    for table in TABLES:
        op.execute(f"DELETE FROM {table} WHERE code::text NOT IN ({labels})")


def _drop_budget_measured() -> None:
    """Refaz o tipo `government_event_type` sem `BUDGET_MEASURED`, apagando esses eventos."""
    connection = op.get_bind()
    values = connection.execute(
        sa.text("SELECT unnest(enum_range(NULL::government_event_type))::text")
    ).scalars()
    labels = ", ".join(f"'{value}'" for value in values if value != "BUDGET_MEASURED")
    op.execute("DELETE FROM event_government WHERE event_type = 'BUDGET_MEASURED'")
    op.execute("ALTER TYPE government_event_type RENAME TO government_event_type_old")
    op.execute(f"CREATE TYPE government_event_type AS ENUM ({labels})")
    op.execute(
        "ALTER TABLE event_government ALTER COLUMN event_type TYPE government_event_type"
        " USING event_type::text::government_event_type"
    )
    op.execute("DROP TYPE government_event_type_old")


# O dado de cada ação de profissão só vem nela; o lançamento antigo da ação fica sem ele
DETAIL_CHECK = "event_cashflow_profession_detail_by_action_check"
DETAIL_CONDITION = (
    "(sold_share IS NULL OR (profession_action IS NOT NULL AND profession_action IN ('sell_capital')))"
    " AND (price_deviation IS NULL OR (profession_action IS NOT NULL AND profession_action IN ('set_price')))"
    " AND ((locked_dollar IS NULL AND spot_dollar IS NULL)"
    " OR (profession_action IS NOT NULL AND profession_action IN ('exchange_lock_ended')))"
    " AND (commission_capped IS NULL OR event_type IN ('SALARY'))"
)
DETAIL_COLUMNS: tuple[tuple[str, sa.types.TypeEngine], ...] = (
    ("sold_share", sa.Numeric(precision=6, scale=4)),
    ("price_deviation", sa.Numeric(precision=10, scale=6)),
    ("locked_dollar", sa.Numeric(precision=20, scale=6)),
    ("spot_dollar", sa.Numeric(precision=20, scale=6)),
    ("commission_capped", sa.Boolean()),
)


def upgrade() -> None:
    # O nome da partida em que a conquista saiu, que sobrevive à exclusão dela; quem já
    # perdeu a partida fica sem o nome
    op.add_column(
        "achievements", sa.Column("simulation_name", sa.Text(), nullable=True)
    )
    op.execute(
        "UPDATE achievements SET simulation_name = simulations.name"
        " FROM simulations WHERE simulations.id = achievements.simulation_id"
    )
    for name, type_ in DETAIL_COLUMNS:
        op.add_column("event_cashflow", sa.Column(name, type_, nullable=True))
    op.create_check_constraint(DETAIL_CHECK, "event_cashflow", DETAIL_CONDITION)
    # O tipo da ordem de origem da execução; as linhas antigas ficam sem ele
    op.add_column(
        "event_equity",
        sa.Column(
            "order_type",
            postgresql.ENUM(name="order_type", create_type=False),
            nullable=True,
        ),
    )
    # A conquista que sai do catálogo some de quem a tinha, junto do progresso dela
    _delete_codes_outside(NEW_CODES)
    _recreate_type(NEW_CODES)
    # O fechamento mensal das contas públicas ganha tipo próprio no log do governo
    op.execute(
        "ALTER TYPE government_event_type ADD VALUE IF NOT EXISTS 'BUDGET_MEASURED'"
    )


def downgrade() -> None:
    op.drop_constraint(DETAIL_CHECK, "event_cashflow", type_="check")
    for name, _ in reversed(DETAIL_COLUMNS):
        op.drop_column("event_cashflow", name)
    # Os códigos novos não existem no tipo antigo
    _delete_codes_outside(OLD_CODES)
    _recreate_type(OLD_CODES)
    _drop_budget_measured()
    op.drop_column("event_equity", "order_type")
    op.drop_column("achievements", "simulation_name")
