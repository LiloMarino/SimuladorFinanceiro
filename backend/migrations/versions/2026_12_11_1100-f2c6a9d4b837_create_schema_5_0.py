"""create schema 5.0

Revision ID: f2c6a9d4b837
Revises:
Create Date: 2026-12-11 11:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "f2c6a9d4b837"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Os prontos do app: o que cada um não traz vem do padrão ao carregar
BUILT_IN_PRESETS: list[tuple[str, dict[str, object]]] = [
    (
        "Iniciante",
        {
            "start_date": "2018-01-01",
            "end_date": "2022-12-31",
            "starting_cash": "10000",
            "monthly_contribution": "500",
            "game_type": "CLASSIC",
            "victory_criterion": "NETWORTH",
        },
    ),
    (
        "Clássico",
        {
            "start_date": "2010-01-01",
            "end_date": "2024-12-31",
            "starting_cash": "100000",
            "monthly_contribution": "1000",
            "game_type": "CLASSIC",
            "victory_criterion": "SCORE",
        },
    ),
    (
        "Realista",
        {
            "start_date": "2000-01-01",
            "end_date": "2024-12-31",
            "game_type": "FINANCIAL_INDEPENDENCE",
            "price_impact_enabled": True,
            "price_impact_k": 0.02,
            "price_impact_decay_days": 20,
            "show_equivalent_rate": False,
            "show_maturity_projection": False,
            "show_chart_hints": False,
        },
    ),
]


def upgrade() -> None:
    op.create_table(
        "fetch_logs",
        sa.Column(
            "series",
            sa.Enum(
                "CDI",
                "SELIC",
                "IPCA",
                "IBOV",
                "GDP_GROWTH",
                "UNEMPLOYMENT",
                "PTAX",
                "FOCUS_SELIC",
                "FOCUS_IPCA",
                "FOCUS_GDP",
                "FOCUS_FX",
                "FED_FUNDS",
                "IVG_R",
                "IGP_M",
                "TR",
                name="indicator_series",
            ),
            nullable=False,
        ),
        sa.Column("attempted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("succeeded_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("series", name="fetch_logs_pkey"),
    )
    op.create_table(
        "generated_futures",
        sa.Column("id", sa.SmallInteger(), nullable=False),
        sa.Column("seed", sa.BigInteger(), nullable=False),
        sa.Column("temperature", sa.Numeric(precision=4, scale=2), nullable=False),
        sa.Column("inflation_level", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("surge_frequency", sa.Numeric(precision=4, scale=2), nullable=False),
        sa.Column("surge_intensity", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("until", sa.Date(), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("real_advanced_until", sa.Date(), nullable=True),
        sa.CheckConstraint("id = 1", name="generated_futures_single_row"),
        sa.PrimaryKeyConstraint("id", name="generated_futures_pkey"),
    )
    op.create_table(
        "import_settings",
        sa.Column("id", sa.SmallInteger(), nullable=False),
        sa.Column(
            "correct_price_errors",
            sa.Boolean(),
            server_default=sa.text("true"),
            nullable=False,
        ),
        sa.CheckConstraint("id = 1", name="import_settings_single_row"),
        sa.PrimaryKeyConstraint("id", name="import_settings_pkey"),
    )
    presets = op.create_table(
        "presets",
        sa.Column("id", sa.Integer(), sa.Identity(always=True), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column(
            "built_in", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
        sa.Column("config", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="presets_pkey"),
    )
    op.create_index(
        "presets_name_lower_key",
        "presets",
        [sa.literal_column("lower(name)")],
        unique=True,
    )
    op.bulk_insert(
        presets,
        [
            {"name": name, "built_in": True, "config": config}
            for name, config in BUILT_IN_PRESETS
        ],
    )
    op.create_table(
        "sectors",
        sa.Column(
            "id",
            sa.Integer(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=2147483647,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("name", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="sectors_pkey"),
        sa.UniqueConstraint("name", name="sectors_name_key"),
    )
    op.create_table(
        "simulations",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("random_seed", sa.BigInteger(), nullable=False),
        sa.Column(
            "is_backtest", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
        sa.Column("rules", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column(
            "result",
            postgresql.JSONB(none_as_null=True, astext_type=sa.Text()),
            nullable=True,
        ),
        sa.Column("result_as_of", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_simulated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "jsonb_typeof(result) <> 'null'",
            name="simulations_result_not_json_null_check",
        ),
        sa.PrimaryKeyConstraint("id", name="simulations_pkey"),
        sa.UniqueConstraint("name", name="simulations_name_key"),
    )
    op.create_table(
        "ticker_profiles",
        sa.Column("ticker", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=True),
        sa.Column("quote_type", sa.Text(), nullable=True),
        sa.Column("sector", sa.Text(), nullable=True),
        sa.Column("industry", sa.Text(), nullable=True),
        sa.Column("shares_outstanding", sa.BigInteger(), nullable=True),
        sa.Column(
            "fetched_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("ticker", name="ticker_profiles_pkey"),
    )
    op.create_table(
        "users",
        sa.Column(
            "id",
            sa.Integer(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=2147483647,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("client_id", sa.Uuid(), nullable=False),
        sa.Column("nickname", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "settings",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="users_pkey"),
        sa.UniqueConstraint("client_id", name="users_client_id_key"),
        sa.UniqueConstraint("nickname", name="users_nickname_key"),
    )
    op.create_table(
        "achievement_progress",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column(
            "code",
            sa.Enum(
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
                name="achievement_code",
            ),
            nullable=False,
        ),
        sa.Column("best", sa.Numeric(precision=30, scale=6), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="achievement_progress_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", "code", name="achievement_progress_pkey"),
    )
    op.create_table(
        "achievements",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column(
            "code",
            sa.Enum(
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
                name="achievement_code",
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=True),
        sa.Column("unlocked_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("game_date", sa.Date(), nullable=False),
        sa.Column("seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="achievements_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="achievements_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", "code", name="achievements_pkey"),
    )
    op.create_table(
        "candle_challenge_stats",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("hits", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column(
            "best_streak", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
        sa.Column("best_streak_on", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="candle_challenge_stats_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", name="candle_challenge_stats_pkey"),
    )
    op.create_table(
        "economic_indicator_history",
        sa.Column(
            "series",
            sa.Enum(
                "CDI",
                "SELIC",
                "IPCA",
                "IBOV",
                "GDP_GROWTH",
                "UNEMPLOYMENT",
                "PTAX",
                "FOCUS_SELIC",
                "FOCUS_IPCA",
                "FOCUS_GDP",
                "FOCUS_FX",
                "FED_FUNDS",
                "IVG_R",
                "IGP_M",
                "TR",
                name="indicator_series",
            ),
            nullable=False,
        ),
        sa.Column("ref_date", sa.Date(), nullable=False),
        sa.Column("value", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column(
            "origin", sa.Enum("REAL", "GENERATED", name="data_origin"), nullable=False
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="economic_indicator_history_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "series",
            "ref_date",
            "simulation_id",
            name="economic_indicator_history_key",
            postgresql_nulls_not_distinct=True,
        ),
    )
    op.create_index(
        "economic_indicator_history_simulation_id_idx",
        "economic_indicator_history",
        ["simulation_id"],
        unique=False,
        postgresql_where=sa.text("simulation_id IS NOT NULL"),
    )
    op.create_table(
        "event_government",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "event_type",
            sa.Enum(
                "PARTY_FOUNDED",
                "COMPUTER_PARTY_ADDED",
                "COMPUTER_PARTY_REMOVED",
                "PARTY_JOINED",
                "PARTY_LEFT",
                "MEMBER_EXPELLED",
                "CONTRIBUTION_SET",
                "TICKET_SET",
                "VICE_INVITED",
                "VICE_WITHDRAWN",
                "VICE_ANSWERED",
                "CAMPAIGN_SPENT",
                "CAMPAIGN_LEFTOVER",
                "DONATION_MADE",
                "CAMPAIGN_ACTION",
                "ELECTION_ROUND",
                "TERM_STARTED",
                "MEASURE_PROPOSED",
                "MEASURE_WITHDRAWN",
                "MEASURE_VOTED",
                "APPROVAL_MEASURED",
                "IMPEACHED",
                "PROMISES_SET",
                "PROMISES_WEIGHED",
                "PROMISES_SETTLED",
                "RUNOFF_ENDORSED",
                "RUNOFF_CONTRIBUTION",
                "RUNOFF_POLL",
                "HOUSE_ELECTED",
                "BLOC_GUIDED",
                "GUIDANCE_RULE_SET",
                "IMPEACHMENT_REQUESTED",
                "IMPEACHMENT_VOTED",
                "DEAL_PROPOSED",
                "DEAL_ANSWERED",
                "DEAL_WITHDRAWN",
                "DEAL_BROKEN",
                "PARTIES_PREPARED",
                "SELIC_SET",
                "SELIC_DECIDED",
                "STATE_ORDER_SET",
                "STATE_ORDERS_IN_FORCE",
                "STATE_COMPANY_FOUNDING_FAILED",
                "SOVEREIGN_FAVORITISM",
                "FEDERATION_PROPOSED",
                "FEDERATION_WITHDRAWN",
                "FEDERATION_ANSWERED",
                "FEDERATION_LEFT",
                "FEDERATION_ENDED",
                name="government_event_type",
            ),
            nullable=False,
        ),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="event_government_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="event_government_pkey"),
    )
    op.create_index(
        "event_government_simulation_id_idx",
        "event_government",
        ["simulation_id", "id"],
        unique=False,
    )
    op.create_table(
        "fixed_income_assets",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("asset_uuid", sa.Uuid(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("issuer", sa.Text(), nullable=False),
        sa.Column(
            "investment_type",
            sa.Enum(
                "CDB",
                "LCI",
                "LCA",
                "TESOURO_DIRETO",
                "DOLLAR_ACCOUNT",
                name="investment_type",
            ),
            nullable=False,
        ),
        sa.Column(
            "rate_type",
            sa.Enum("SELIC", "IPCA", "CDI", "PREFIXADO", "FED_FUNDS", name="rate_type"),
            nullable=False,
        ),
        sa.Column("maturity_date", sa.Date(), nullable=False),
        sa.Column("interest_rate", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "daily_liquidity",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column("player_cap", sa.Numeric(precision=20, scale=2), nullable=True),
        sa.Column("offered_until", sa.Date(), nullable=True),
        sa.Column("risk_premium", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="fixed_income_assets_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fixed_income_assets_pkey"),
        sa.UniqueConstraint(
            "simulation_id",
            "asset_uuid",
            name="fixed_income_assets_simulation_uuid_key",
        ),
        sa.UniqueConstraint(
            "simulation_id", "id", name="fixed_income_assets_simulation_id_id_key"
        ),
    )
    op.create_table(
        "last_simulation_settings",
        sa.Column("id", sa.SmallInteger(), nullable=False),
        sa.Column("settings", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("applied_preset_id", sa.Integer(), nullable=True),
        sa.CheckConstraint("id = 1", name="last_simulation_settings_single_row"),
        sa.ForeignKeyConstraint(
            ["applied_preset_id"],
            ["presets.id"],
            name="last_simulation_settings_applied_preset_id_fkey",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name="last_simulation_settings_pkey"),
    )
    op.create_table(
        "news",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("news_date", sa.Date(), nullable=False),
        sa.Column(
            "news_type",
            sa.Enum(
                "ELECTION_CALENDAR",
                "CAMPAIGN_OPENED",
                "ELECTION_RESULT",
                "CAMPAIGN_ACTION",
                "NAMED_PROGRAM",
                "PARTY_RUPTURE",
                "TERM_STARTED",
                "MEASURE_PROPOSED",
                "MEASURE_VOTED",
                "PARTY_LIFE",
                "CAMPAIGN",
                "COPOM_DECISION",
                "MONTHLY_INFLATION",
                "IBOVESPA_EXTREME",
                "STRONG_MOVE",
                "WEEK_HIGH",
                "HISTORICAL_MILESTONE",
                "FUND_FEE_CHANGED",
                "FUND_OFFER_OPENED",
                "FUND_ISSUANCE_OPENED",
                "FUND_ISSUANCE_CLOSED",
                "FUND_BUYBACK_OPENED",
                "FUND_ASSEMBLY_CALLED",
                "FUND_ASSEMBLY_REPLACED",
                "FUND_ASSEMBLY_KEPT",
                "FUND_MERGED",
                "STATE_COMPANY_FOUNDED",
                "STATE_PRIVATIZATION_OPENED",
                "STATE_PRIVATIZATION_CLOSED",
                "STATE_CONTROL_IN_FORCE",
                "STATE_CONTROL_RELEASED",
                "STATE_DIVIDEND_POLICY_CHANGED",
                "SOVEREIGN_FUND_FUNDED",
                "SOVEREIGN_FUND_BOUGHT",
                "SOVEREIGN_FUND_SOLD",
                "SOVEREIGN_FUND_FAVORITISM",
                name="news_type",
            ),
            nullable=False,
        ),
        sa.Column("headline", sa.Text(), nullable=False),
        sa.Column("dek", sa.Text(), nullable=True),
        sa.Column("party_abbrs", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("change_pct", sa.Numeric(precision=8, scale=2), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="news_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="news_pkey"),
    )
    op.create_index(
        "news_simulation_date_idx", "news", ["simulation_id", "news_date"], unique=False
    )
    op.create_table(
        "players",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "kind",
            sa.Enum("HUMAN", "BOT", "FUND", "SOVEREIGN_FUND", name="player_kind"),
            nullable=False,
        ),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("nickname", sa.Text(), nullable=True),
        sa.Column("client_id", sa.Uuid(), nullable=False),
        sa.Column(
            "color",
            sa.Enum(
                "chart-1",
                "chart-2",
                "chart-3",
                "chart-4",
                "chart-5",
                "chart-6",
                "chart-7",
                "chart-8",
                "chart-9",
                "chart-10",
                "chart-11",
                "chart-12",
                name="player_color",
            ),
            nullable=True,
        ),
        sa.Column("team", sa.SmallInteger(), nullable=True),
        sa.Column("party", sa.Text(), nullable=True),
        sa.Column("starting_cash", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("founding_ban_lifted_on", sa.Date(), nullable=True),
        sa.Column(
            "forced_layoff_days",
            postgresql.ARRAY(sa.Date()),
            server_default=sa.text("'{}'::date[]"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "(color IS NOT NULL) = (kind IN ('BOT', 'HUMAN'))",
            name="players_color_by_kind_check",
        ),
        sa.CheckConstraint(
            "(kind IN ('BOT', 'HUMAN')) OR (team IS NULL AND party IS NULL)",
            name="players_team_party_by_kind_check",
        ),
        sa.CheckConstraint(
            "(nickname IS NOT NULL) = (kind IN ('BOT'))",
            name="players_nickname_by_kind_check",
        ),
        sa.CheckConstraint(
            "(user_id IS NOT NULL) = (kind IN ('HUMAN'))",
            name="players_user_by_kind_check",
        ),
        sa.CheckConstraint("team BETWEEN 1 AND 10", name="players_team_check"),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="players_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="players_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="players_pkey"),
        sa.UniqueConstraint("id", "kind", name="players_id_kind_key"),
        sa.UniqueConstraint(
            "simulation_id", "client_id", name="players_simulation_id_client_id_key"
        ),
        sa.UniqueConstraint(
            "simulation_id", "color", name="players_simulation_id_color_key"
        ),
        sa.UniqueConstraint("simulation_id", "id", name="players_simulation_id_id_key"),
        sa.UniqueConstraint(
            "simulation_id", "user_id", name="players_simulation_id_user_id_key"
        ),
    )
    op.create_index(
        "players_sovereign_fund_key",
        "players",
        ["simulation_id"],
        unique=True,
        postgresql_where=sa.text("kind = 'SOVEREIGN_FUND'"),
    )
    op.create_table(
        "segments",
        sa.Column(
            "id",
            sa.Integer(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=2147483647,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("sector_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["sector_id"],
            ["sectors.id"],
            name="segments_sector_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="segments_pkey"),
        sa.UniqueConstraint("sector_id", "name", name="segments_sector_id_name_key"),
    )
    op.create_table(
        "sovereign_fund_flows",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column(
            "kind",
            sa.Enum("CONTRIBUTION", "SALE", "DIVIDEND", name="sovereign_flow_kind"),
            nullable=False,
        ),
        sa.Column("amount", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("measure_id", sa.Integer(), nullable=True),
        sa.CheckConstraint("amount > 0", name="sovereign_fund_flows_amount_check"),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="sovereign_fund_flows_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="sovereign_fund_flows_pkey"),
        sa.UniqueConstraint(
            "simulation_id",
            "kind",
            "measure_id",
            name="sovereign_fund_flows_measure_key",
        ),
    )
    op.create_table(
        "event_fixed_income",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("asset_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "event_type",
            sa.Enum(
                "BUY",
                "REDEEM",
                "TRANSFER_IN",
                "TRANSFER_OUT",
                name="fixed_income_event_type",
            ),
            nullable=False,
        ),
        sa.Column("amount", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("tax_withheld", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("fx_rate", sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id", "asset_id"],
            ["fixed_income_assets.simulation_id", "fixed_income_assets.id"],
            name="event_fixed_income_asset_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="event_fixed_income_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="event_fixed_income_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="event_fixed_income_pkey"),
    )
    op.create_index(
        "event_fixed_income_simulation_player_idx",
        "event_fixed_income",
        ["simulation_id", "player_id", "event_date"],
        unique=False,
    )
    op.create_table(
        "loans",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "kind", sa.Enum("CREDIT", "PAYROLL", name="loan_kind"), nullable=False
        ),
        sa.Column("annual_rate", sa.Numeric(precision=10, scale=6), nullable=False),
        sa.Column("term_months", sa.Integer(), nullable=False),
        sa.Column(
            "grade",
            sa.Enum(
                "AAA", "AA", "A", "BBB", "BB", "B", "CCC", "D", name="credit_grade"
            ),
            nullable=True,
        ),
        sa.Column("contracted_on", sa.Date(), nullable=False),
        sa.Column("principal", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.CheckConstraint(
            "(grade IS NOT NULL) = (kind = 'CREDIT')", name="loans_grade_by_kind_check"
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="loans_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="loans_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="loans_pkey"),
        sa.UniqueConstraint("simulation_id", "id", name="loans_simulation_id_id_key"),
    )
    op.create_index(
        "loans_simulation_player_idx",
        "loans",
        ["simulation_id", "player_id"],
        unique=False,
    )
    op.create_table(
        "profession_periods",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column(
            "profession",
            sa.Enum(
                "CLT",
                "PUBLIC_SERVANT",
                "ENTREPRENEUR",
                "RETIREE",
                "WELFARE",
                "LANDLORD",
                "EXPORTER",
                "BANKER",
                "FREELANCER",
                "BROKER",
                "HEIR",
                "NEW_GRADUATE",
                "ADMINISTRATOR",
                "COMMISSIONED",
                "OFFERS_BANKER",
                name="profession",
            ),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="profession_periods_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "simulation_id", "player_id", "start_date", name="profession_periods_pkey"
        ),
    )
    op.create_table(
        "profession_states",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("state", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="profession_states_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "simulation_id", "player_id", name="profession_states_pkey"
        ),
    )
    op.create_table(
        "real_estate_properties",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "size",
            sa.Enum("STUDIO", "TWO_BEDROOM", "HOUSE", name="property_size"),
            nullable=False,
        ),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("base_price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("offer_month", sa.Date(), nullable=True),
        sa.Column("contract_rent", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("contract_start", sa.Date(), nullable=False),
        sa.Column(
            "status",
            sa.Enum("RENTED", "VACANT", "SELLING", "SOLD", name="property_status"),
            nullable=False,
        ),
        sa.Column("vacant_since", sa.Date(), nullable=True),
        sa.Column("sale_due", sa.Date(), nullable=True),
        sa.Column("sold_on", sa.Date(), nullable=True),
        sa.CheckConstraint(
            "(sale_due IS NOT NULL) = (status = 'SELLING')",
            name="real_estate_properties_sale_due_by_status_check",
        ),
        sa.CheckConstraint(
            "(sold_on IS NOT NULL) = (status = 'SOLD')",
            name="real_estate_properties_sold_on_by_status_check",
        ),
        sa.CheckConstraint(
            "(vacant_since IS NOT NULL) = (status = 'VACANT')",
            name="real_estate_properties_vacant_since_by_status_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="real_estate_properties_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="real_estate_properties_pkey"),
        sa.UniqueConstraint(
            "simulation_id", "id", name="real_estate_properties_simulation_id_id_key"
        ),
    )
    op.create_index(
        "real_estate_properties_player_idx",
        "real_estate_properties",
        ["simulation_id", "player_id"],
        unique=False,
    )
    op.create_table(
        "snapshots",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("snapshot_date", sa.Date(), nullable=False),
        sa.Column("total_fixed", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("total_cash", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "total_contribution", sa.Numeric(precision=20, scale=6), nullable=False
        ),
        sa.Column("total_debt", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "total_locked",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "equity_stock",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "equity_fii",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "equity_etf",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "equity_bdr",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "equity_crypto",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "equity_fund",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "short_value",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "collateral_cash",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "margin_loan",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "total_equity",
            sa.Numeric(precision=20, scale=6),
            sa.Computed(
                "equity_stock + equity_fii + equity_etf + equity_bdr + equity_crypto + equity_fund + short_value + collateral_cash - margin_loan",
                persisted=True,
            ),
            nullable=False,
        ),
        sa.Column(
            "total_networth",
            sa.Numeric(precision=20, scale=6),
            sa.Computed(
                "total_cash + equity_stock + equity_fii + equity_etf + equity_bdr + equity_crypto + equity_fund + short_value + collateral_cash - margin_loan + total_fixed + total_locked - total_debt",
                persisted=True,
            ),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="snapshots_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="snapshots_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "simulation_id", "player_id", "snapshot_date", name="snapshots_pkey"
        ),
    )
    op.create_table(
        "stocks",
        sa.Column(
            "id",
            sa.Integer(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=2147483647,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("ticker", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column(
            "asset_class",
            sa.Enum("STOCK", "FII", "ETF", "BDR", "CRYPTO", "FUND", name="asset_class"),
            nullable=False,
        ),
        sa.Column("currency", sa.Enum("BRL", "USD", name="currency"), nullable=False),
        sa.Column(
            "origin",
            sa.Enum("DOMESTIC", "FOREIGN", name="asset_origin"),
            nullable=False,
        ),
        sa.Column("segment_id", sa.Integer(), nullable=True),
        sa.Column("simulation_id", sa.BigInteger(), nullable=True),
        sa.ForeignKeyConstraint(
            ["segment_id"],
            ["segments.id"],
            name="stocks_segment_id_fkey",
            onupdate="CASCADE",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="stocks_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="stocks_pkey"),
        sa.UniqueConstraint("simulation_id", "id", name="stocks_simulation_id_id_key"),
        sa.UniqueConstraint(
            "simulation_id",
            "ticker",
            name="stocks_ticker_key",
            postgresql_nulls_not_distinct=True,
        ),
    )
    op.create_table(
        "summaries",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=True),
        sa.Column("game_date", sa.Date(), nullable=False),
        sa.Column("kind", sa.Enum("YEAR_REVIEW", name="summary_kind"), nullable=False),
        sa.Column("content", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="summaries_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="summaries_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="summaries_pkey"),
    )
    op.create_index(
        "summaries_simulation_player_idx",
        "summaries",
        ["simulation_id", "player_id"],
        unique=False,
    )
    op.create_table(
        "chart_drawings",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column(
            "kind",
            sa.Enum(
                "trend",
                "horizontal",
                "channel",
                "rectangle",
                "fibonacci",
                "text",
                name="drawing_kind",
            ),
            nullable=False,
        ),
        sa.Column("points", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("text", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="chart_drawings_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="chart_drawings_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="chart_drawings_stock_id_fkey",
            onupdate="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="chart_drawings_pkey"),
    )
    op.create_index(
        "chart_drawings_player_stock_idx",
        "chart_drawings",
        ["simulation_id", "player_id", "stock_id"],
        unique=False,
    )
    op.create_table(
        "event_cashflow",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "event_type",
            sa.Enum(
                "DIVIDEND",
                "CONTRIBUTION",
                "TAX",
                "SALARY",
                "EXPENSE",
                "UNEXPECTED_EXPENSE",
                "UNEXPECTED_INCOME",
                "OVERDRAFT_INTEREST",
                "LOAN_PROCEEDS",
                "LOAN_PAYMENT",
                "PAYROLL_PAYMENT",
                "CAMPAIGN_CONTRIBUTION",
                "CAMPAIGN_DONATION",
                "CAMPAIGN_ACTION",
                "PRESIDENT_LEGACY",
                "FUND_TRANSFER_OUT",
                "FUND_TRANSFER_IN",
                "FUND_MANAGEMENT_FEE",
                "FUND_PERFORMANCE_FEE",
                "FUND_MANAGEMENT_FEE_INCOME",
                "FUND_PERFORMANCE_FEE_INCOME",
                "FUND_OFFER_PROCEEDS",
                "OFFER_COMMISSION",
                "FUND_MAKER_SUBSCRIPTION",
                "FUND_DISTRIBUTION",
                "FUND_MERGE_EXIT",
                "FUND_MERGE_OUT",
                "FUND_MERGE_IN",
                "PROFESSION_SWITCHED",
                "PROFESSION_ACTION",
                "PROFESSION_EXPENSE",
                "FGTS_WITHDRAWAL",
                "CAPITAL_INCOME",
                "CAPITAL_REINVESTMENT",
                "LEVERAGE_COLLATERAL_LOCK",
                "LEVERAGE_COLLATERAL_RELEASE",
                "LEVERAGE_LOAN_PROCEEDS",
                "LEVERAGE_LOAN_PAYMENT",
                "SHORT_RENTAL_PAID",
                "SHORT_RENTAL_INCOME",
                "MARGIN_INTEREST",
                "SHORT_DIVIDEND_PAID",
                "LEVERAGE_FI_BLOCK",
                "LEVERAGE_FI_UNBLOCK",
                "LEVERAGE_LOAN_CAPITALIZED",
                "LEVERAGE_FORCED_BUYBACK",
                "LEVERAGE_FORCED_SALE",
                "STOCK_BUY",
                "STOCK_SELL",
                "STOCK_SHORT_SELL",
                "STOCK_COVER",
                "STOCK_BUY_FORCED",
                "STOCK_SELL_FORCED",
                "ORDER_RESERVE",
                "ORDER_RESERVE_REFUND",
                "FIXED_INCOME_INVEST",
                "FIXED_INCOME_REDEEM",
                "FIXED_INCOME_MATURITY",
                "FIXED_INCOME_AUTO_REDEEM",
                "INITIAL_DEPOSIT",
                "SPLIT_FRACTION_SALE",
                "FUND_SUBSCRIPTION",
                "FUND_BUYBACK",
                "DEBUG_DEPOSIT",
                "DEBUG_WITHDRAW",
                "SOVEREIGN_FUND_CONTRIBUTION",
                "SOVEREIGN_FUND_RETURN",
                name="cashflow_event_type",
            ),
            nullable=False,
        ),
        sa.Column("amount", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "life_event",
            sa.Enum(
                "REPAIR",
                "HEALTH",
                "HOME_REPAIR",
                "APPLIANCE",
                "PHONE",
                "TRAFFIC_FINE",
                "VET",
                "DENTIST",
                "CARD_SCAM",
                "EMERGENCY_TRIP",
                "CONDO_FEE",
                "RELATIVE_HELP",
                "LAYOFF",
                "SETBACK",
                "TAX_REFUND",
                "WORK_BONUS",
                "RAFFLE",
                "SMALL_INHERITANCE",
                "USED_SALE",
                "FAMILY_GIFT",
                "BOOM",
                name="life_event",
            ),
            nullable=True,
        ),
        sa.Column(
            "profession",
            sa.Enum(
                "CLT",
                "PUBLIC_SERVANT",
                "ENTREPRENEUR",
                "RETIREE",
                "WELFARE",
                "LANDLORD",
                "EXPORTER",
                "BANKER",
                "FREELANCER",
                "BROKER",
                "HEIR",
                "NEW_GRADUATE",
                "ADMINISTRATOR",
                "COMMISSIONED",
                "OFFERS_BANKER",
                name="profession",
            ),
            nullable=True,
        ),
        sa.Column(
            "profession_action",
            sa.Enum(
                "property_bought",
                "property_sold",
                "property_vacated",
                "property_rented",
                "property_readjusted",
                "overtime_on",
                "overtime_off",
                "overtime_ended",
                "overtime_available",
                "exchange_lock",
                "export_mix",
                "exchange_lock_ended",
                "set_price",
                "set_reinvest_share",
                "sell_capital",
                "convert_pension",
                "redeem_pension",
                "enroll_course",
                "savings_released",
                "savings_postponed",
                "leave_home",
                "exam_enrolled",
                "exam_passed",
                "exam_failed",
                "enroll_graduation",
                "enroll_specialization",
                "enroll_masters",
                "enroll_doctorate",
                "conclude_graduation",
                "conclude_specialization",
                "conclude_masters",
                "conclude_doctorate",
                "sector_clt",
                "sector_entrepreneur",
                "sector_exporter",
                "sector_banker",
                "sector_freelancer",
                "sector_broker",
                name="profession_action",
            ),
            nullable=True,
        ),
        sa.Column("stock_id", sa.Integer(), nullable=True),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column(
            "covered_type",
            sa.Enum(
                "DIVIDEND",
                "CONTRIBUTION",
                "TAX",
                "SALARY",
                "EXPENSE",
                "UNEXPECTED_EXPENSE",
                "UNEXPECTED_INCOME",
                "OVERDRAFT_INTEREST",
                "LOAN_PROCEEDS",
                "LOAN_PAYMENT",
                "PAYROLL_PAYMENT",
                "CAMPAIGN_CONTRIBUTION",
                "CAMPAIGN_DONATION",
                "CAMPAIGN_ACTION",
                "PRESIDENT_LEGACY",
                "FUND_TRANSFER_OUT",
                "FUND_TRANSFER_IN",
                "FUND_MANAGEMENT_FEE",
                "FUND_PERFORMANCE_FEE",
                "FUND_MANAGEMENT_FEE_INCOME",
                "FUND_PERFORMANCE_FEE_INCOME",
                "FUND_OFFER_PROCEEDS",
                "OFFER_COMMISSION",
                "FUND_MAKER_SUBSCRIPTION",
                "FUND_DISTRIBUTION",
                "FUND_MERGE_EXIT",
                "FUND_MERGE_OUT",
                "FUND_MERGE_IN",
                "PROFESSION_SWITCHED",
                "PROFESSION_ACTION",
                "PROFESSION_EXPENSE",
                "FGTS_WITHDRAWAL",
                "CAPITAL_INCOME",
                "CAPITAL_REINVESTMENT",
                "LEVERAGE_COLLATERAL_LOCK",
                "LEVERAGE_COLLATERAL_RELEASE",
                "LEVERAGE_LOAN_PROCEEDS",
                "LEVERAGE_LOAN_PAYMENT",
                "SHORT_RENTAL_PAID",
                "SHORT_RENTAL_INCOME",
                "MARGIN_INTEREST",
                "SHORT_DIVIDEND_PAID",
                "LEVERAGE_FI_BLOCK",
                "LEVERAGE_FI_UNBLOCK",
                "LEVERAGE_LOAN_CAPITALIZED",
                "LEVERAGE_FORCED_BUYBACK",
                "LEVERAGE_FORCED_SALE",
                "STOCK_BUY",
                "STOCK_SELL",
                "STOCK_SHORT_SELL",
                "STOCK_COVER",
                "STOCK_BUY_FORCED",
                "STOCK_SELL_FORCED",
                "ORDER_RESERVE",
                "ORDER_RESERVE_REFUND",
                "FIXED_INCOME_INVEST",
                "FIXED_INCOME_REDEEM",
                "FIXED_INCOME_MATURITY",
                "FIXED_INCOME_AUTO_REDEEM",
                "INITIAL_DEPOSIT",
                "SPLIT_FRACTION_SALE",
                "FUND_SUBSCRIPTION",
                "FUND_BUYBACK",
                "DEBUG_DEPOSIT",
                "DEBUG_WITHDRAW",
                "SOVEREIGN_FUND_CONTRIBUTION",
                "SOVEREIGN_FUND_RETURN",
                name="cashflow_event_type",
            ),
            nullable=True,
        ),
        sa.Column("property_id", sa.BigInteger(), nullable=True),
        sa.Column("property_rent", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("igpm_rate", sa.Numeric(precision=10, scale=6), nullable=True),
        sa.CheckConstraint(
            "((property_id IS NOT NULL) = (profession_action IS NOT NULL AND profession_action IN ('property_bought', 'property_readjusted', 'property_rented', 'property_sold', 'property_vacated'))) AND ((property_rent IS NOT NULL) = (profession_action IS NOT NULL AND profession_action IN ('property_bought', 'property_readjusted', 'property_rented', 'property_vacated'))) AND ((igpm_rate IS NOT NULL) = (profession_action IS NOT NULL AND profession_action IN ('property_readjusted')))",
            name="event_cashflow_property_by_action_check",
        ),
        sa.CheckConstraint(
            "(covered_type IS NOT NULL) = (event_type IN ('FIXED_INCOME_AUTO_REDEEM'))",
            name="event_cashflow_covered_type_by_type_check",
        ),
        sa.CheckConstraint(
            "(life_event IS NOT NULL) = (event_type IN ('UNEXPECTED_EXPENSE', 'UNEXPECTED_INCOME'))",
            name="event_cashflow_life_event_by_type_check",
        ),
        sa.CheckConstraint(
            "(profession IS NOT NULL) = (event_type IN ('PROFESSION_SWITCHED'))",
            name="event_cashflow_profession_by_type_check",
        ),
        sa.CheckConstraint(
            "(profession_action IS NOT NULL) = (event_type IN ('PROFESSION_ACTION', 'PROFESSION_EXPENSE'))",
            name="event_cashflow_profession_action_by_type_check",
        ),
        sa.CheckConstraint(
            "(quantity IS NOT NULL) = (event_type IN ('FUND_BUYBACK', 'FUND_SUBSCRIPTION', 'ORDER_RESERVE', 'ORDER_RESERVE_REFUND', 'SPLIT_FRACTION_SALE', 'STOCK_BUY', 'STOCK_BUY_FORCED', 'STOCK_COVER', 'STOCK_SELL', 'STOCK_SELL_FORCED', 'STOCK_SHORT_SELL'))",
            name="event_cashflow_quantity_by_type_check",
        ),
        sa.CheckConstraint(
            "(stock_id IS NOT NULL) = (event_type IN ('DIVIDEND', 'FUND_BUYBACK', 'FUND_SUBSCRIPTION', 'LEVERAGE_COLLATERAL_LOCK', 'LEVERAGE_COLLATERAL_RELEASE', 'LEVERAGE_FI_BLOCK', 'LEVERAGE_FI_UNBLOCK', 'LEVERAGE_FORCED_BUYBACK', 'LEVERAGE_FORCED_SALE', 'LEVERAGE_LOAN_CAPITALIZED', 'LEVERAGE_LOAN_PAYMENT', 'LEVERAGE_LOAN_PROCEEDS', 'MARGIN_INTEREST', 'ORDER_RESERVE', 'ORDER_RESERVE_REFUND', 'SHORT_DIVIDEND_PAID', 'SHORT_RENTAL_INCOME', 'SHORT_RENTAL_PAID', 'SPLIT_FRACTION_SALE', 'STOCK_BUY', 'STOCK_BUY_FORCED', 'STOCK_COVER', 'STOCK_SELL', 'STOCK_SELL_FORCED', 'STOCK_SHORT_SELL'))",
            name="event_cashflow_stock_by_type_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="event_cashflow_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "property_id"],
            ["real_estate_properties.simulation_id", "real_estate_properties.id"],
            name="event_cashflow_property_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="event_cashflow_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="event_cashflow_stock_id_fkey",
            onupdate="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="event_cashflow_pkey"),
    )
    op.create_index(
        "event_cashflow_simulation_player_idx",
        "event_cashflow",
        ["simulation_id", "player_id", "event_date"],
        unique=False,
    )
    op.create_table(
        "event_credit",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("loan_id", sa.Uuid(), nullable=False),
        sa.Column(
            "event_type",
            sa.Enum(
                "CONTRACT",
                "INSTALLMENT_PAID",
                "INSTALLMENT_LATE",
                "OVERDUE_PAID",
                "PREPAYMENT",
                "PAYOFF",
                "PAYROLL_CONTRACT",
                "PAYROLL_INSTALLMENT",
                name="credit_event_type",
            ),
            nullable=False,
        ),
        sa.Column("amount", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("installment_number", sa.Integer(), nullable=True),
        sa.Column(
            "prepayment_mode",
            sa.Enum(
                "SHORTEN_TERM", "REDUCE_INSTALLMENT", name="credit_prepayment_mode"
            ),
            nullable=True,
        ),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.CheckConstraint(
            "(installment_number IS NOT NULL) = (event_type IN ('INSTALLMENT_LATE', 'INSTALLMENT_PAID', 'OVERDUE_PAID', 'PAYROLL_INSTALLMENT'))",
            name="event_credit_installment_by_type_check",
        ),
        sa.CheckConstraint(
            "(prepayment_mode IS NOT NULL) = (event_type IN ('PREPAYMENT'))",
            name="event_credit_prepayment_mode_by_type_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "loan_id"],
            ["loans.simulation_id", "loans.id"],
            name="event_credit_loan_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="event_credit_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="event_credit_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="event_credit_pkey"),
    )
    op.create_index(
        "event_credit_simulation_player_idx",
        "event_credit",
        ["simulation_id", "player_id", "event_date"],
        unique=False,
    )
    op.create_table(
        "event_equity",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column(
            "event_type",
            sa.Enum(
                "BUY",
                "SELL",
                "SPLIT",
                "FRACTION_SELL",
                "TRANSFER_IN",
                "TRANSFER_OUT",
                "MERGE_IN",
                "MERGE_OUT",
                "LENDING_ON",
                "LENDING_RETURN_REQUESTED",
                "LENDING_RETURNED",
                name="equity_event_type",
            ),
            nullable=False,
        ),
        sa.Column("quantity", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column("impact_factor", sa.Numeric(), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="event_equity_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="event_equity_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="event_equity_stock_id_fkey",
            onupdate="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="event_equity_pkey"),
    )
    op.create_index(
        "event_equity_simulation_player_idx",
        "event_equity",
        ["simulation_id", "player_id", "event_date"],
        unique=False,
    )
    op.create_table(
        "funds",
        sa.Column("id", sa.BigInteger(), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "kind",
            sa.Enum("HUMAN", "BOT", "FUND", "SOVEREIGN_FUND", name="player_kind"),
            nullable=False,
        ),
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column("founder_player_id", sa.BigInteger(), nullable=False),
        sa.Column("manager_player_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "quotas",
            sa.Numeric(precision=20, scale=8),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "maker_quotas",
            sa.Numeric(precision=20, scale=8),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "maker_cash",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("offer_remaining", sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column("listed_on", sa.Date(), nullable=True),
        sa.Column("offer_quotas", sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column("offer_price", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("offer_closed_on", sa.Date(), nullable=True),
        sa.Column("takeover_offer_on", sa.Date(), nullable=True),
        sa.Column("management_fee", sa.Numeric(precision=8, scale=6), nullable=False),
        sa.Column("performance_fee", sa.Numeric(precision=8, scale=6), nullable=False),
        sa.Column(
            "pending_management_fee", sa.Numeric(precision=8, scale=6), nullable=True
        ),
        sa.Column(
            "pending_performance_fee", sa.Numeric(precision=8, scale=6), nullable=True
        ),
        sa.Column("pending_from", sa.Date(), nullable=True),
        sa.Column("high_water_mark", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("high_water_mark_on", sa.Date(), nullable=True),
        sa.Column("last_performance_on", sa.Date(), nullable=True),
        sa.Column(
            "distribution_rate",
            sa.Numeric(precision=8, scale=6),
            server_default=sa.text("0.95"),
            nullable=False,
        ),
        sa.Column(
            "pending_distribution_rate", sa.Numeric(precision=8, scale=6), nullable=True
        ),
        sa.Column("manager_since", sa.Date(), nullable=True),
        sa.Column("leave_manager_player_id", sa.BigInteger(), nullable=True),
        sa.Column("leave_heir_share", sa.Numeric(precision=8, scale=6), nullable=True),
        sa.Column(
            "month_dividends",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "month_interest",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "month_sales_gain",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "month_fees",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "management_fee_payable",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "performance_fee_payable",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("merged_into_fund_id", sa.BigInteger(), nullable=True),
        sa.Column("merged_on", sa.Date(), nullable=True),
        sa.CheckConstraint("kind = 'FUND'", name="funds_kind_check"),
        sa.ForeignKeyConstraint(
            ["id", "kind"],
            ["players.id", "players.kind"],
            name="funds_player_kind_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["merged_into_fund_id"],
            ["funds.id"],
            name="funds_merged_into_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "founder_player_id"],
            ["players.simulation_id", "players.id"],
            name="funds_founder_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "id"],
            ["players.simulation_id", "players.id"],
            name="funds_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "leave_manager_player_id"],
            ["players.simulation_id", "players.id"],
            name="funds_leave_manager_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "manager_player_id"],
            ["players.simulation_id", "players.id"],
            name="funds_manager_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "stock_id"],
            ["stocks.simulation_id", "stocks.id"],
            name="funds_stock_fkey",
            onupdate="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="funds_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="funds_pkey"),
        sa.UniqueConstraint("simulation_id", "id", name="funds_simulation_id_id_key"),
        sa.UniqueConstraint(
            "simulation_id", "stock_id", name="funds_simulation_stock_key"
        ),
    )
    op.create_table(
        "house_recommendations",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("report_month", sa.Date(), nullable=False),
        sa.Column("issued_on", sa.Date(), nullable=False),
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column("side", sa.Enum("buy", "sell", name="order_action"), nullable=False),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("target", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("deadline", sa.Date(), nullable=False),
        sa.Column("result", sa.Enum("hit", "miss", name="house_result"), nullable=True),
        sa.Column("result_price", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("resolved_on", sa.Date(), nullable=True),
        sa.CheckConstraint(
            "num_nonnulls(result, result_price, resolved_on) IN (0, 3)",
            name="house_recommendations_resolution_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="house_recommendations_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="house_recommendations_stock_id_fkey",
            onupdate="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="house_recommendations_pkey"),
    )
    op.create_index(
        "house_recommendations_simulation_month_idx",
        "house_recommendations",
        ["simulation_id", "report_month"],
        unique=False,
    )
    op.create_table(
        "news_stocks",
        sa.Column("news_id", sa.BigInteger(), nullable=False),
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["news_id"],
            ["news.id"],
            name="news_stocks_news_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="news_stocks_stock_id_fkey",
            onupdate="CASCADE",
        ),
        sa.PrimaryKeyConstraint("news_id", "stock_id", name="news_stocks_pkey"),
    )
    op.create_index("news_stocks_stock_idx", "news_stocks", ["stock_id"], unique=False)
    op.create_table(
        "player_daily_stats",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("periods", sa.Integer(), nullable=False),
        sa.Column("returns", sa.Integer(), nullable=False),
        sa.Column("quota", sa.Numeric(), nullable=False),
        sa.Column("peak", sa.Numeric(), nullable=False),
        sa.Column("max_drawdown", sa.Numeric(), nullable=False),
        sa.Column("underwater", sa.Integer(), nullable=False),
        sa.Column("longest_underwater", sa.Integer(), nullable=False),
        sa.Column("log_sum", sa.Numeric(), nullable=False),
        sa.Column("log_squares", sa.Numeric(), nullable=False),
        sa.Column("excess_sum", sa.Numeric(), nullable=False),
        sa.Column("downside_sum", sa.Numeric(), nullable=False),
        sa.Column("month", sa.Date(), nullable=True),
        sa.Column("month_value", sa.Numeric(), nullable=False),
        sa.Column("month_cdi", sa.Numeric(), nullable=False),
        sa.Column("worst_month", sa.Numeric(), nullable=True),
        sa.Column("months", sa.Integer(), nullable=False),
        sa.Column("months_above_cdi", sa.Integer(), nullable=False),
        sa.Column("positive_months", sa.Integer(), nullable=False),
        sa.Column("cdi_growth", sa.Numeric(), nullable=False),
        sa.Column("ibov_base", sa.Numeric(), nullable=True),
        sa.Column("ibov_level", sa.Numeric(), nullable=True),
        sa.Column("log_return", sa.Numeric(), nullable=True),
        sa.Column("drawdown", sa.Numeric(), nullable=True),
        sa.Column("score", sa.Numeric(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id", "day"],
            [
                "snapshots.simulation_id",
                "snapshots.player_id",
                "snapshots.snapshot_date",
            ],
            name="player_daily_stats_snapshot_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "simulation_id", "player_id", "day", name="player_daily_stats_pkey"
        ),
    )
    op.create_table(
        "state_companies",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column(
            "origin",
            sa.Enum("IMPORTED", "FOUNDED", name="state_company_origin"),
            nullable=False,
        ),
        sa.Column("government_share", sa.Numeric(precision=6, scale=5), nullable=False),
        sa.Column("shares", sa.BigInteger(), nullable=False),
        sa.Column(
            "lever",
            sa.Enum("FUEL", "ENERGY", "BANK", name="state_lever"),
            nullable=True,
        ),
        sa.Column(
            "size",
            sa.Enum("SMALL", "MEDIUM", "LARGE", name="state_company_size"),
            nullable=True,
        ),
        sa.Column(
            "invested",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("mean_return", sa.Numeric(precision=8, scale=6), nullable=True),
        sa.Column("seed", sa.BigInteger(), nullable=True),
        sa.Column(
            "status",
            sa.Enum("ACTIVE", "PRIVATIZING", "PRIVATIZED", name="state_company_status"),
            nullable=False,
        ),
        sa.Column("founded_on", sa.Date(), nullable=True),
        sa.Column("offer_opened_on", sa.Date(), nullable=True),
        sa.Column("privatized_on", sa.Date(), nullable=True),
        sa.Column("proceeds", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.CheckConstraint(
            "(offer_opened_on IS NOT NULL) = (status IN ('PRIVATIZED', 'PRIVATIZING'))",
            name="state_companies_offer_by_status_check",
        ),
        sa.CheckConstraint(
            "(size IS NOT NULL) = (origin = 'FOUNDED')",
            name="state_companies_size_by_origin_check",
        ),
        sa.CheckConstraint(
            "num_nonnulls(mean_return, seed, founded_on) = (CASE WHEN origin = 'FOUNDED' THEN 3 ELSE 0 END)",
            name="state_companies_founding_by_origin_check",
        ),
        sa.CheckConstraint(
            "num_nonnulls(privatized_on, proceeds) = (CASE WHEN status = 'PRIVATIZED' THEN 2 ELSE 0 END)",
            name="state_companies_privatization_by_status_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="state_companies_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="state_companies_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="state_companies_pkey"),
        sa.UniqueConstraint(
            "simulation_id", "id", name="state_companies_simulation_id_id_key"
        ),
        sa.UniqueConstraint(
            "simulation_id", "stock_id", name="state_companies_simulation_stock_key"
        ),
    )
    op.create_table(
        "state_owned_stocks",
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column("government_share", sa.Numeric(precision=6, scale=5), nullable=False),
        sa.Column("shares", sa.BigInteger(), nullable=False),
        sa.Column(
            "lever",
            sa.Enum("FUEL", "ENERGY", "BANK", name="state_lever"),
            nullable=True,
        ),
        sa.CheckConstraint(
            "government_share > 0 AND government_share <= 1",
            name="state_owned_stocks_share_check",
        ),
        sa.CheckConstraint("shares > 0", name="state_owned_stocks_shares_check"),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="state_owned_stocks_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("stock_id", name="state_owned_stocks_pkey"),
    )
    op.create_table(
        "stock_corporate_events",
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column("ex_date", sa.Date(), nullable=False),
        sa.Column(
            "kind",
            sa.Enum("SPLIT", "DIVIDEND", name="corporate_event_kind"),
            nullable=False,
        ),
        sa.Column("value", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column(
            "origin",
            sa.Enum("REAL", "GENERATED", name="data_origin"),
            server_default=sa.text("'REAL'"),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="stock_corporate_events_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="stock_corporate_events_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "stock_id",
            "ex_date",
            "kind",
            "simulation_id",
            name="stock_corporate_events_key",
            postgresql_nulls_not_distinct=True,
        ),
    )
    op.create_index(
        "stock_corporate_events_simulation_id_idx",
        "stock_corporate_events",
        ["simulation_id"],
        unique=False,
        postgresql_where=sa.text("simulation_id IS NOT NULL"),
    )
    op.create_table(
        "stock_price_history",
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column("price_date", sa.Date(), nullable=False),
        sa.Column("open", sa.Double(precision=53), nullable=False),
        sa.Column("high", sa.Double(precision=53), nullable=False),
        sa.Column("low", sa.Double(precision=53), nullable=False),
        sa.Column("close", sa.Double(precision=53), nullable=False),
        sa.Column("volume", sa.BigInteger(), nullable=False),
        sa.Column(
            "origin",
            sa.Enum("REAL", "GENERATED", name="data_origin"),
            server_default=sa.text("'REAL'"),
            nullable=False,
        ),
        sa.Column(
            "price_corrected",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="stock_price_history_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="stock_price_history_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "stock_id",
            "price_date",
            "simulation_id",
            name="stock_price_history_key",
            postgresql_nulls_not_distinct=True,
        ),
    )
    op.create_index(
        "stock_price_history_simulation_id_idx",
        "stock_price_history",
        ["simulation_id"],
        unique=False,
        postgresql_where=sa.text("simulation_id IS NOT NULL"),
    )
    op.create_table(
        "fund_assemblies",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("convener_player_id", sa.BigInteger(), nullable=False),
        sa.Column("candidate_player_id", sa.BigInteger(), nullable=True),
        sa.Column("previous_manager_player_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "agenda",
            sa.Enum(
                "REPLACE_MANAGER", "FEE_INCREASE", "MERGE", name="fund_assembly_agenda"
            ),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum(
                "INVITED",
                "VOTING",
                "REPLACED",
                "KEPT",
                "APPROVED",
                "REJECTED",
                "DECLINED",
                "EXPIRED",
                "CANCELLED",
                name="fund_assembly_status",
            ),
            nullable=False,
        ),
        sa.Column("called_on", sa.Date(), nullable=False),
        sa.Column("started_on", sa.Date(), nullable=True),
        sa.Column("ends_on", sa.Date(), nullable=False),
        sa.Column("closed_on", sa.Date(), nullable=True),
        sa.Column("in_favor_quotas", sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column("against_quotas", sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column(
            "abstention_quotas", sa.Numeric(precision=20, scale=8), nullable=True
        ),
        sa.Column(
            "previous_management_fee", sa.Numeric(precision=8, scale=6), nullable=True
        ),
        sa.Column(
            "previous_performance_fee", sa.Numeric(precision=8, scale=6), nullable=True
        ),
        sa.Column(
            "proposed_management_fee", sa.Numeric(precision=8, scale=6), nullable=True
        ),
        sa.Column(
            "proposed_performance_fee", sa.Numeric(precision=8, scale=6), nullable=True
        ),
        sa.Column("partner_fund_id", sa.BigInteger(), nullable=True),
        sa.Column(
            "absorbed", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
        sa.Column("merge_shortfall", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.CheckConstraint(
            "(candidate_player_id IS NOT NULL) = (agenda = 'REPLACE_MANAGER')",
            name="fund_assemblies_candidate_by_agenda_check",
        ),
        sa.CheckConstraint(
            "(partner_fund_id IS NOT NULL) = (agenda = 'MERGE')",
            name="fund_assemblies_partner_by_agenda_check",
        ),
        sa.CheckConstraint(
            "merge_shortfall IS NULL OR agenda = 'MERGE'",
            name="fund_assemblies_shortfall_by_agenda_check",
        ),
        sa.CheckConstraint(
            "num_nonnulls(previous_management_fee, previous_performance_fee, proposed_management_fee, proposed_performance_fee) = (CASE WHEN agenda = 'FEE_INCREASE' THEN 4 ELSE 0 END)",
            name="fund_assemblies_fees_by_agenda_check",
        ),
        sa.ForeignKeyConstraint(
            ["partner_fund_id"],
            ["funds.id"],
            name="fund_assemblies_partner_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "candidate_player_id"],
            ["players.simulation_id", "players.id"],
            name="fund_assemblies_candidate_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "convener_player_id"],
            ["players.simulation_id", "players.id"],
            name="fund_assemblies_convener_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            name="fund_assemblies_fund_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "previous_manager_player_id"],
            ["players.simulation_id", "players.id"],
            name="fund_assemblies_previous_manager_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_assemblies_pkey"),
        sa.UniqueConstraint(
            "simulation_id", "id", name="fund_assemblies_simulation_id_id_key"
        ),
    )
    op.create_table(
        "fund_buybacks",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("announced_on", sa.Date(), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("max_price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("bought", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("paid", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "state",
            sa.Enum("open", "done", "canceled", name="fund_buyback_state"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            name="fund_buybacks_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_buybacks_pkey"),
    )
    op.create_table(
        "fund_comanager_events",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "kind",
            sa.Enum("joined", "left", name="fund_comanager_event_kind"),
            nullable=False,
        ),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("share", sa.Numeric(precision=7, scale=6), nullable=True),
        sa.CheckConstraint(
            "(share IS NOT NULL) = (kind = 'joined')",
            name="fund_comanager_events_share_by_kind_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            name="fund_comanager_events_fund_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="fund_comanager_events_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_comanager_events_pkey"),
    )
    op.create_table(
        "fund_comanagers",
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column(
            "status",
            sa.Enum("INVITED", "ACTIVE", name="fund_comanager_status"),
            nullable=False,
        ),
        sa.Column("share", sa.Numeric(precision=7, scale=6), nullable=False),
        sa.Column("pending_share", sa.Numeric(precision=7, scale=6), nullable=True),
        sa.Column("pending_from", sa.Date(), nullable=True),
        sa.Column("invited_on", sa.Date(), nullable=False),
        sa.Column("since", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            name="fund_comanagers_fund_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="fund_comanagers_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("fund_id", "player_id", name="fund_comanagers_pkey"),
    )
    op.create_table(
        "fund_days",
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("nav", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("quotas", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("traded_quantity", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("traded_value", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("ranking_price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "fee_payable",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "loan_debt",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            name="fund_days_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("fund_id", "day", name="fund_days_pkey"),
    )
    op.create_table(
        "fund_directed_issuances",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("buyer_player_id", sa.BigInteger(), nullable=False),
        sa.Column("quotas", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("offered_on", sa.Date(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "OFFERED",
                "ACCEPTED",
                "DECLINED",
                "EXPIRED",
                "CANCELLED",
                name="fund_directed_issuance_status",
            ),
            nullable=False,
        ),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("settled_on", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id", "buyer_player_id"],
            ["players.simulation_id", "players.id"],
            name="fund_directed_issuances_buyer_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            name="fund_directed_issuances_fund_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_directed_issuances_pkey"),
    )
    op.create_table(
        "fund_distributions",
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("cum_date", sa.Date(), nullable=False),
        sa.Column("realized_profit", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("rate", sa.Numeric(precision=8, scale=6), nullable=False),
        sa.Column("quotas", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("per_quota", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("paid_per_quota", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("paid", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("paid_on", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            name="fund_distributions_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("fund_id", "cum_date", name="fund_distributions_pkey"),
    )
    op.create_table(
        "fund_issuances",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("announced_on", sa.Date(), nullable=False),
        sa.Column("quotas", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("preference_ends_on", sa.Date(), nullable=False),
        sa.Column("ends_on", sa.Date(), nullable=False),
        sa.Column("closed_on", sa.Date(), nullable=True),
        sa.Column("book_price", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            name="fund_issuances_fund_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_issuances_pkey"),
        sa.UniqueConstraint(
            "simulation_id", "id", name="fund_issuances_simulation_id_id_key"
        ),
    )
    op.create_table(
        "state_company_months",
        sa.Column("state_company_id", sa.BigInteger(), nullable=False),
        sa.Column("month", sa.Date(), nullable=False),
        sa.Column("fair_value", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("profit", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "treasury_dividend", sa.Numeric(precision=20, scale=6), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["state_company_id"],
            ["state_companies.id"],
            name="state_company_months_state_company_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "state_company_id", "month", name="state_company_months_pkey"
        ),
    )
    op.create_table(
        "state_offer_reservations",
        sa.Column("state_company_id", sa.BigInteger(), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("reserved_on", sa.Date(), nullable=False),
        sa.CheckConstraint(
            "quantity > 0", name="state_offer_reservations_quantity_check"
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="state_offer_reservations_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "state_company_id"],
            ["state_companies.simulation_id", "state_companies.id"],
            name="state_offer_reservations_state_company_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "state_company_id", "player_id", name="state_offer_reservations_pkey"
        ),
    )
    op.create_table(
        "strategy_logs",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("fund_id", sa.BigInteger(), nullable=True),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column(
            "kind",
            sa.Enum(
                "order",
                "enabled",
                "switched",
                "params",
                "disabled",
                "error",
                "error_seen",
                "resumed",
                name="strategy_log_kind",
            ),
            nullable=False,
        ),
        sa.Column(
            "strategy_key",
            sa.Enum(
                "buy_and_hold",
                "cdi_100",
                "target_rebalance",
                "moving_average_cross",
                "rsi",
                "volume_breakout",
                "momentum_12m",
                "fund_quotas",
                "state_companies",
                name="strategy_key",
            ),
            nullable=True,
        ),
        sa.Column(
            "params",
            postgresql.JSONB(none_as_null=True, astext_type=sa.Text()),
            nullable=True,
        ),
        sa.Column(
            "action",
            sa.Enum(
                "buy",
                "sell",
                "cancel",
                "invest",
                "redeem",
                "take_loan",
                "prepay_loan",
                "payoff_loan",
                "pay_overdue",
                name="strategy_action",
            ),
            nullable=True,
        ),
        sa.Column("stock_id", sa.Integer(), nullable=True),
        sa.Column("asset_uuid", sa.Uuid(), nullable=True),
        sa.Column("loan_id", sa.Uuid(), nullable=True),
        sa.Column("quantity", sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column(
            "order_type",
            sa.Enum("market", "limit", "stop", "stop_limit", name="order_type"),
            nullable=True,
        ),
        sa.Column("order_id", sa.Text(), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "executed",
                "partial",
                "open",
                "canceled",
                "refused",
                name="strategy_order_status",
            ),
            nullable=True,
        ),
        sa.Column("detail", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "(action IS NOT NULL) = (kind = 'order')",
            name="strategy_logs_action_by_kind_check",
        ),
        sa.CheckConstraint(
            "(kind = 'order' AND (params IS NULL OR (action IS NOT NULL AND action IN ('pay_overdue', 'payoff_loan', 'prepay_loan', 'take_loan')))) OR (kind <> 'order' AND (params IS NOT NULL) = (kind IN ('enabled', 'error', 'params', 'resumed', 'switched')))",
            name="strategy_logs_params_by_kind_check",
        ),
        sa.CheckConstraint(
            "(quantity IS NULL OR kind IN ('disabled', 'enabled', 'switched') OR (kind = 'order' AND action IN ('buy', 'cancel', 'sell'))) AND (quantity IS NOT NULL OR NOT (kind IN ('disabled', 'enabled', 'switched') OR (kind = 'order' AND action IN ('buy', 'sell'))))",
            name="strategy_logs_quantity_by_kind_check",
        ),
        sa.CheckConstraint(
            "(status IS NOT NULL) = (kind = 'order')",
            name="strategy_logs_status_by_kind_check",
        ),
        sa.CheckConstraint(
            "(stock_id IS NULL OR (action IS NOT NULL AND action IN ('buy', 'cancel', 'sell'))) AND (asset_uuid IS NULL OR (action IS NOT NULL AND action IN ('invest', 'redeem'))) AND (loan_id IS NULL OR (action IS NOT NULL AND action IN ('pay_overdue', 'payoff_loan', 'prepay_loan', 'take_loan')))",
            name="strategy_logs_target_by_action_check",
        ),
        sa.CheckConstraint(
            "(strategy_key IS NOT NULL) = (NOT kind IN ('disabled', 'error_seen'))",
            name="strategy_logs_key_by_kind_check",
        ),
        sa.CheckConstraint(
            "jsonb_typeof(params) <> 'null'",
            name="strategy_logs_params_not_json_null_check",
        ),
        sa.CheckConstraint(
            "kind <> 'error' OR (reason IS NOT NULL AND detail IS NOT NULL)",
            name="strategy_logs_error_by_kind_check",
        ),
        sa.CheckConstraint(
            "kind = 'order' OR (stock_id IS NULL AND asset_uuid IS NULL AND loan_id IS NULL AND price IS NULL AND order_type IS NULL AND order_id IS NULL)",
            name="strategy_logs_order_columns_by_kind_check",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "asset_uuid"],
            ["fixed_income_assets.simulation_id", "fixed_income_assets.asset_uuid"],
            name="strategy_logs_asset_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            name="strategy_logs_fund_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "loan_id"],
            ["loans.simulation_id", "loans.id"],
            name="strategy_logs_loan_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="strategy_logs_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="strategy_logs_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stocks.id"],
            name="strategy_logs_stock_id_fkey",
            onupdate="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="strategy_logs_pkey"),
    )
    op.create_index(
        "strategy_logs_order_idx",
        "strategy_logs",
        ["simulation_id", "order_id"],
        unique=False,
    )
    op.create_index(
        "strategy_logs_player_idx",
        "strategy_logs",
        ["simulation_id", "player_id", "event_date"],
        unique=False,
    )
    op.create_table(
        "fund_assembly_votes",
        sa.Column("assembly_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("in_favor", sa.Boolean(), nullable=False),
        sa.Column("voted_on", sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id", "assembly_id"],
            ["fund_assemblies.simulation_id", "fund_assemblies.id"],
            name="fund_assembly_votes_assembly_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="fund_assembly_votes_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "assembly_id", "player_id", name="fund_assembly_votes_pkey"
        ),
    )
    op.create_table(
        "fund_issuance_rights",
        sa.Column("issuance_id", sa.BigInteger(), nullable=False),
        sa.Column("player_id", sa.BigInteger(), nullable=False),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("rights", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("bought", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id", "issuance_id"],
            ["fund_issuances.simulation_id", "fund_issuances.id"],
            name="fund_issuance_rights_issuance_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "player_id"],
            ["players.simulation_id", "players.id"],
            name="fund_issuance_rights_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "issuance_id", "player_id", name="fund_issuance_rights_pkey"
        ),
    )
    op.create_table(
        "fund_offer_sales",
        sa.Column(
            "id",
            sa.BigInteger(),
            sa.Identity(
                always=True,
                start=1,
                increment=1,
                minvalue=1,
                maxvalue=9223372036854775807,
                cycle=False,
                cache=1,
            ),
            nullable=False,
        ),
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("buyer_player_id", sa.BigInteger(), nullable=True),
        sa.Column("quotas", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("issuance_id", sa.BigInteger(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id", "buyer_player_id"],
            ["players.simulation_id", "players.id"],
            name="fund_offer_sales_buyer_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "fund_id"],
            ["funds.simulation_id", "funds.id"],
            name="fund_offer_sales_fund_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id", "issuance_id"],
            ["fund_issuances.simulation_id", "fund_issuances.id"],
            name="fund_offer_sales_issuance_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_offer_sales_pkey"),
    )


def downgrade() -> None:
    op.drop_table("fund_offer_sales")
    op.drop_table("fund_issuance_rights")
    op.drop_table("fund_assembly_votes")
    op.drop_index("strategy_logs_player_idx", table_name="strategy_logs")
    op.drop_index("strategy_logs_order_idx", table_name="strategy_logs")
    op.drop_table("strategy_logs")
    op.drop_table("state_offer_reservations")
    op.drop_table("state_company_months")
    op.drop_table("fund_issuances")
    op.drop_table("fund_distributions")
    op.drop_table("fund_directed_issuances")
    op.drop_table("fund_days")
    op.drop_table("fund_comanagers")
    op.drop_table("fund_comanager_events")
    op.drop_table("fund_buybacks")
    op.drop_table("fund_assemblies")
    op.drop_index(
        "stock_price_history_simulation_id_idx",
        table_name="stock_price_history",
        postgresql_where=sa.text("simulation_id IS NOT NULL"),
    )
    op.drop_table("stock_price_history")
    op.drop_index(
        "stock_corporate_events_simulation_id_idx",
        table_name="stock_corporate_events",
        postgresql_where=sa.text("simulation_id IS NOT NULL"),
    )
    op.drop_table("stock_corporate_events")
    op.drop_table("state_owned_stocks")
    op.drop_table("state_companies")
    op.drop_table("player_daily_stats")
    op.drop_index("news_stocks_stock_idx", table_name="news_stocks")
    op.drop_table("news_stocks")
    op.drop_index(
        "house_recommendations_simulation_month_idx", table_name="house_recommendations"
    )
    op.drop_table("house_recommendations")
    op.drop_table("funds")
    op.drop_index("event_equity_simulation_player_idx", table_name="event_equity")
    op.drop_table("event_equity")
    op.drop_index("event_credit_simulation_player_idx", table_name="event_credit")
    op.drop_table("event_credit")
    op.drop_index("event_cashflow_simulation_player_idx", table_name="event_cashflow")
    op.drop_table("event_cashflow")
    op.drop_index("chart_drawings_player_stock_idx", table_name="chart_drawings")
    op.drop_table("chart_drawings")
    op.drop_index("summaries_simulation_player_idx", table_name="summaries")
    op.drop_table("summaries")
    op.drop_table("stocks")
    op.drop_table("snapshots")
    op.drop_index(
        "real_estate_properties_player_idx", table_name="real_estate_properties"
    )
    op.drop_table("real_estate_properties")
    op.drop_table("profession_states")
    op.drop_table("profession_periods")
    op.drop_index("loans_simulation_player_idx", table_name="loans")
    op.drop_table("loans")
    op.drop_index(
        "event_fixed_income_simulation_player_idx", table_name="event_fixed_income"
    )
    op.drop_table("event_fixed_income")
    op.drop_table("sovereign_fund_flows")
    op.drop_table("segments")
    op.drop_index(
        "players_sovereign_fund_key",
        table_name="players",
        postgresql_where=sa.text("kind = 'SOVEREIGN_FUND'"),
    )
    op.drop_table("players")
    op.drop_index("news_simulation_date_idx", table_name="news")
    op.drop_table("news")
    op.drop_table("last_simulation_settings")
    op.drop_table("fixed_income_assets")
    op.drop_index("event_government_simulation_id_idx", table_name="event_government")
    op.drop_table("event_government")
    op.drop_index(
        "economic_indicator_history_simulation_id_idx",
        table_name="economic_indicator_history",
        postgresql_where=sa.text("simulation_id IS NOT NULL"),
    )
    op.drop_table("economic_indicator_history")
    op.drop_table("candle_challenge_stats")
    op.drop_table("achievements")
    op.drop_table("achievement_progress")
    op.drop_table("users")
    op.drop_table("ticker_profiles")
    op.drop_table("simulations")
    op.drop_table("sectors")
    op.drop_index("presets_name_lower_key", table_name="presets")
    op.drop_table("presets")
    op.drop_table("import_settings")
    op.drop_table("generated_futures")
    op.drop_table("fetch_logs")
    # Os ENUM nativos do Postgres sobrevivem ao drop das tabelas que os usam
    for enum_name in (
        "achievement_code",
        "asset_class",
        "asset_origin",
        "cashflow_event_type",
        "corporate_event_kind",
        "credit_event_type",
        "credit_grade",
        "credit_prepayment_mode",
        "currency",
        "data_origin",
        "drawing_kind",
        "equity_event_type",
        "fixed_income_event_type",
        "fund_assembly_agenda",
        "fund_assembly_status",
        "fund_buyback_state",
        "fund_comanager_event_kind",
        "fund_comanager_status",
        "fund_directed_issuance_status",
        "government_event_type",
        "house_result",
        "indicator_series",
        "investment_type",
        "life_event",
        "loan_kind",
        "news_type",
        "order_action",
        "order_type",
        "player_color",
        "player_kind",
        "profession",
        "profession_action",
        "property_size",
        "property_status",
        "rate_type",
        "sovereign_flow_kind",
        "state_company_origin",
        "state_company_size",
        "state_company_status",
        "state_lever",
        "strategy_action",
        "strategy_key",
        "strategy_log_kind",
        "strategy_order_status",
        "summary_kind",
    ):
        sa.Enum(name=enum_name).drop(op.get_bind())
