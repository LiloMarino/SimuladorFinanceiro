"""create schema 5.0

Revision ID: b2e6d9f4a173
Revises:
Create Date: 2026-12-10 12:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "b2e6d9f4a173"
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
        sa.Column(
            "version", sa.BigInteger(), server_default=sa.text("0"), nullable=False
        ),
        sa.PrimaryKeyConstraint(
            "series", "ref_date", "version", name="economic_indicator_history_pkey"
        ),
    )
    op.create_table(
        "fetch_log",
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
        sa.PrimaryKeyConstraint("series", name="fetch_log_pkey"),
    )
    op.create_table(
        "generated_future",
        sa.Column("id", sa.SmallInteger(), nullable=False),
        sa.Column("seed", sa.BigInteger(), nullable=False),
        sa.Column("temperature", sa.Numeric(precision=4, scale=2), nullable=False),
        sa.Column("inflation_level", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("surge_frequency", sa.Numeric(precision=4, scale=2), nullable=False),
        sa.Column("surge_intensity", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("until", sa.Date(), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("real_advanced_until", sa.Date(), nullable=True),
        sa.CheckConstraint("id = 1", name="generated_future_single_row"),
        sa.PrimaryKeyConstraint("id", name="generated_future_pkey"),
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
    preset = op.create_table(
        "preset",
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
        sa.PrimaryKeyConstraint("id", name="preset_pkey"),
    )
    op.create_index(
        "preset_name_lower_key",
        "preset",
        [sa.literal_column("lower(name)")],
        unique=True,
    )
    op.bulk_insert(
        preset,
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
        sa.Column("result", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("result_as_of", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_simulated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="simulations_pkey"),
        sa.UniqueConstraint("name", name="simulations_name_key"),
    )
    op.create_table(
        "ticker_profile",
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
        sa.PrimaryKeyConstraint("ticker", name="ticker_profile_pkey"),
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
        sa.Column(
            "is_bot", sa.Boolean(), server_default=sa.text("false"), nullable=False
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "settings",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name="users_pkey"),
        sa.UniqueConstraint("client_id", name="users_client_id_key"),
    )
    op.create_index(
        "users_nickname_key",
        "users",
        ["nickname"],
        unique=True,
        postgresql_where=sa.text("NOT is_bot"),
    )
    op.create_table(
        "achievement_progress",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("code", sa.Text(), nullable=False),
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
        sa.Column("code", sa.Text(), nullable=False),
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
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("ticker", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("points", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("text", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="chart_drawings_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="chart_drawings_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="chart_drawings_pkey"),
    )
    op.create_index(
        "chart_drawings_player_ticker_idx",
        "chart_drawings",
        ["simulation_id", "user_id", "ticker"],
        unique=False,
    )
    op.create_table(
        "fixed_income_asset",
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
            name="fixed_income_asset_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fixed_income_asset_pkey"),
        sa.UniqueConstraint(
            "simulation_id", "asset_uuid", name="fixed_income_asset_simulation_uuid_key"
        ),
    )
    op.create_table(
        "government_event",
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
        sa.Column("event_type", sa.Text(), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="government_event_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="government_event_pkey"),
    )
    op.create_index(
        "government_event_simulation_id_idx",
        "government_event",
        ["simulation_id", "id"],
        unique=False,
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
        sa.Column("ticker", sa.Text(), nullable=False),
        sa.Column("side", sa.Text(), nullable=False),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("target", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("deadline", sa.Date(), nullable=False),
        sa.Column("result", sa.Text(), nullable=True),
        sa.Column("result_price", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("resolved_on", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="house_recommendations_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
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
        "last_simulation_settings",
        sa.Column("id", sa.SmallInteger(), nullable=False),
        sa.Column("settings", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("applied_preset_id", sa.Integer(), nullable=True),
        sa.CheckConstraint("id = 1", name="last_simulation_settings_single_row"),
        sa.ForeignKeyConstraint(
            ["applied_preset_id"],
            ["preset.id"],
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
        sa.Column("news_type", sa.Text(), nullable=False),
        sa.Column("headline", sa.Text(), nullable=False),
        sa.Column("dek", sa.Text(), nullable=True),
        sa.Column(
            "tickers",
            postgresql.ARRAY(sa.Text()),
            server_default=sa.text("'{}'::text[]"),
            nullable=False,
        ),
        sa.Column(
            "party_abbrs",
            postgresql.ARRAY(sa.Text()),
            server_default=sa.text("'{}'::text[]"),
            nullable=False,
        ),
        sa.Column("change_pct", sa.Numeric(precision=8, scale=2), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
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
        "portfolios",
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
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("starting_cash", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="portfolios_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="portfolios_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="portfolios_pkey"),
        sa.UniqueConstraint(
            "simulation_id", "user_id", name="portfolios_simulation_id_user_id_key"
        ),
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
        "simulation_players",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("color", sa.Text(), nullable=False),
        sa.Column("team", sa.SmallInteger(), nullable=True),
        sa.Column("profession", sa.Text(), nullable=True),
        sa.Column("party", sa.Text(), nullable=True),
        sa.Column("founding_ban_lifted_on", sa.Date(), nullable=True),
        sa.Column(
            "forced_layoff_days",
            postgresql.ARRAY(sa.Date()),
            server_default=sa.text("'{}'::date[]"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "team BETWEEN 1 AND 10", name="simulation_players_team_check"
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="simulation_players_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="simulation_players_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "simulation_id", "user_id", name="simulation_players_pkey"
        ),
        sa.UniqueConstraint(
            "simulation_id", "color", name="simulation_players_simulation_id_color_key"
        ),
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
        sa.Column("kind", sa.Text(), nullable=False),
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
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("game_date", sa.Date(), nullable=False),
        sa.Column("kind", sa.Enum("YEAR_REVIEW", name="summary_kind"), nullable=False),
        sa.Column("content", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="summaries_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="summaries_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="summaries_pkey"),
    )
    op.create_index(
        "summaries_simulation_user_idx",
        "summaries",
        ["simulation_id", "user_id"],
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
        sa.Column("portfolio_id", sa.BigInteger(), nullable=False),
        sa.Column("loan_id", sa.Uuid(), nullable=False),
        sa.Column("event_type", sa.Text(), nullable=False),
        sa.Column("amount", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("installment_number", sa.Integer(), nullable=True),
        sa.Column("annual_rate", sa.Numeric(precision=10, scale=6), nullable=True),
        sa.Column("term_months", sa.Integer(), nullable=True),
        sa.Column(
            "grade",
            sa.Enum(
                "AAA", "AA", "A", "BBB", "BB", "B", "CCC", "D", name="credit_grade"
            ),
            nullable=True,
        ),
        sa.Column(
            "prepayment_mode",
            sa.Enum(
                "SHORTEN_TERM", "REDUCE_INSTALLMENT", name="credit_prepayment_mode"
            ),
            nullable=True,
        ),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["portfolio_id"],
            ["portfolios.id"],
            name="event_credit_portfolio_id_fkey",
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
        "event_credit_simulation_portfolio_idx",
        "event_credit",
        ["simulation_id", "portfolio_id", "event_date"],
        unique=False,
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
        sa.Column("portfolio_id", sa.BigInteger(), nullable=False),
        sa.Column("asset_id", sa.BigInteger(), nullable=False),
        sa.Column("event_type", sa.Text(), nullable=False),
        sa.Column("amount", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("tax_withheld", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("fx_rate", sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["asset_id"],
            ["fixed_income_asset.id"],
            name="event_fixed_income_asset_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["portfolio_id"],
            ["portfolios.id"],
            name="event_fixed_income_portfolio_id_fkey",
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
        "event_fixed_income_simulation_portfolio_idx",
        "event_fixed_income",
        ["simulation_id", "portfolio_id", "event_date"],
        unique=False,
    )
    op.create_table(
        "profession_periods",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("profession", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id", "user_id"],
            ["simulation_players.simulation_id", "simulation_players.user_id"],
            name="profession_periods_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "simulation_id", "user_id", "start_date", name="profession_periods_pkey"
        ),
    )
    op.create_table(
        "profession_states",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("state", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.ForeignKeyConstraint(
            ["simulation_id", "user_id"],
            ["simulation_players.simulation_id", "simulation_players.user_id"],
            name="profession_states_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "simulation_id", "user_id", name="profession_states_pkey"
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
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("size", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("base_price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("offer_month", sa.Date(), nullable=True),
        sa.Column("contract_rent", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("contract_start", sa.Date(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("vacant_since", sa.Date(), nullable=True),
        sa.Column("sale_due", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id", "user_id"],
            ["simulation_players.simulation_id", "simulation_players.user_id"],
            name="real_estate_properties_player_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="real_estate_properties_pkey"),
    )
    op.create_index(
        "real_estate_properties_player_idx",
        "real_estate_properties",
        ["simulation_id", "user_id"],
        unique=False,
    )
    op.create_table(
        "snapshots",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("portfolio_id", sa.BigInteger(), nullable=False),
        sa.Column("snapshot_date", sa.Date(), nullable=False),
        sa.Column("total_equity", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("total_fixed", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("total_cash", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "total_contribution", sa.Numeric(precision=20, scale=6), nullable=False
        ),
        sa.Column("total_debt", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("total_networth", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column(
            "total_locked",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "equity_by_class", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["portfolio_id"],
            ["portfolios.id"],
            name="snapshots_portfolio_id_fkey",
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
            "simulation_id", "portfolio_id", "snapshot_date", name="snapshots_pkey"
        ),
    )
    op.create_table(
        "sovereign_funds",
        sa.Column("simulation_id", sa.BigInteger(), nullable=False),
        sa.Column("portfolio_id", sa.BigInteger(), nullable=False),
        sa.Column("client_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(
            ["portfolio_id"],
            ["portfolios.id"],
            name="sovereign_funds_portfolio_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="sovereign_funds_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("simulation_id", name="sovereign_funds_pkey"),
        sa.UniqueConstraint("portfolio_id", name="sovereign_funds_portfolio_id_key"),
    )
    op.create_table(
        "stock",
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
        sa.Column(
            "currency",
            sa.Enum("BRL", "USD", name="currency"),
            server_default=sa.text("'BRL'"),
            nullable=False,
        ),
        sa.Column(
            "origin",
            sa.Enum("DOMESTIC", "FOREIGN", name="asset_origin"),
            server_default=sa.text("'DOMESTIC'"),
            nullable=False,
        ),
        sa.Column("segment_id", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(
            ["segment_id"],
            ["segments.id"],
            name="stock_segment_id_fkey",
            onupdate="CASCADE",
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name="stock_pkey"),
        sa.UniqueConstraint("ticker", name="stock_ticker_key"),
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
        sa.Column("portfolio_id", sa.BigInteger(), nullable=False),
        sa.Column("event_type", sa.Text(), nullable=False),
        sa.Column("amount", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("life_event_key", sa.Text(), nullable=True),
        sa.Column("stock_id", sa.Integer(), nullable=True),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("covered_type", sa.Text(), nullable=True),
        sa.Column(
            "property_detail", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.ForeignKeyConstraint(
            ["portfolio_id"],
            ["portfolios.id"],
            name="event_cashflow_portfolio_id_fkey",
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
            ["stock.id"],
            name="event_cashflow_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="event_cashflow_pkey"),
    )
    op.create_index(
        "event_cashflow_simulation_portfolio_idx",
        "event_cashflow",
        ["simulation_id", "portfolio_id", "event_date"],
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
        sa.Column("portfolio_id", sa.BigInteger(), nullable=False),
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column("event_type", sa.Text(), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=20, scale=8), nullable=False),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["portfolio_id"],
            ["portfolios.id"],
            name="event_equity_portfolio_id_fkey",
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
            ["stock.id"],
            name="event_equity_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="event_equity_pkey"),
    )
    op.create_index(
        "event_equity_simulation_portfolio_idx",
        "event_equity",
        ["simulation_id", "portfolio_id", "event_date"],
        unique=False,
    )
    op.create_table(
        "funds",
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
        sa.Column("portfolio_id", sa.BigInteger(), nullable=False),
        sa.Column("client_id", sa.Uuid(), nullable=False),
        sa.Column("founder_user_id", sa.Integer(), nullable=False),
        sa.Column("manager_user_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column(
            "quotas",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "maker_quotas",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column(
            "maker_cash",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("offer_remaining", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("listed_on", sa.Date(), nullable=True),
        sa.Column("offer_quotas", sa.Numeric(precision=20, scale=6), nullable=True),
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
        sa.Column("leave_manager_user_id", sa.Integer(), nullable=True),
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
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["founder_user_id"],
            ["users.id"],
            name="funds_founder_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["manager_user_id"],
            ["users.id"],
            name="funds_manager_user_id_fkey",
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
            ["portfolio_id"],
            ["portfolios.id"],
            name="funds_portfolio_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="funds_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stock.id"],
            name="funds_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="funds_pkey"),
        sa.UniqueConstraint("portfolio_id", name="funds_portfolio_id_key"),
        sa.UniqueConstraint(
            "simulation_id", "stock_id", name="funds_simulation_stock_key"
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
        sa.Column("origin", sa.Text(), nullable=False),
        sa.Column("government_share", sa.Numeric(precision=6, scale=5), nullable=False),
        sa.Column("shares", sa.BigInteger(), nullable=False),
        sa.Column("lever", sa.Text(), nullable=True),
        sa.Column("size", sa.Text(), nullable=True),
        sa.Column(
            "invested",
            sa.Numeric(precision=20, scale=6),
            server_default=sa.text("0"),
            nullable=False,
        ),
        sa.Column("mean_return", sa.Numeric(precision=8, scale=6), nullable=True),
        sa.Column("seed", sa.BigInteger(), nullable=True),
        sa.Column(
            "status", sa.Text(), server_default=sa.text("'ACTIVE'"), nullable=False
        ),
        sa.Column("founded_on", sa.Date(), nullable=True),
        sa.Column("offer_opened_on", sa.Date(), nullable=True),
        sa.Column("privatized_on", sa.Date(), nullable=True),
        sa.Column("proceeds", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="state_companies_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stock.id"],
            name="state_companies_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="state_companies_pkey"),
        sa.UniqueConstraint(
            "simulation_id", "stock_id", name="state_companies_simulation_stock_key"
        ),
    )
    op.create_table(
        "state_owned_stocks",
        sa.Column("stock_id", sa.Integer(), nullable=False),
        sa.Column("government_share", sa.Numeric(precision=6, scale=5), nullable=False),
        sa.Column("shares", sa.BigInteger(), nullable=False),
        sa.Column("lever", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "government_share > 0 AND government_share <= 1",
            name="state_owned_stocks_share_check",
        ),
        sa.CheckConstraint("shares > 0", name="state_owned_stocks_shares_check"),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stock.id"],
            name="state_owned_stocks_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("stock_id", name="state_owned_stocks_pkey"),
    )
    op.create_table(
        "stock_corporate_event",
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
        sa.Column(
            "version", sa.BigInteger(), server_default=sa.text("0"), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stock.id"],
            name="stock_corporate_event_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint(
            "stock_id", "ex_date", "kind", "version", name="stock_corporate_event_pkey"
        ),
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
        sa.Column(
            "version", sa.BigInteger(), server_default=sa.text("0"), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["stock_id"],
            ["stock.id"],
            name="stock_price_history_stock_id_fkey",
            onupdate="CASCADE",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint(
            "stock_id", "price_date", "version", name="stock_price_history_pkey"
        ),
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
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("convener_user_id", sa.Integer(), nullable=False),
        sa.Column("candidate_user_id", sa.Integer(), nullable=True),
        sa.Column("previous_manager_user_id", sa.Integer(), nullable=False),
        sa.Column(
            "agenda",
            sa.Text(),
            server_default=sa.text("'REPLACE_MANAGER'"),
            nullable=False,
        ),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("called_on", sa.Date(), nullable=False),
        sa.Column("started_on", sa.Date(), nullable=True),
        sa.Column("ends_on", sa.Date(), nullable=False),
        sa.Column("closed_on", sa.Date(), nullable=True),
        sa.Column("in_favor_quotas", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("against_quotas", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column(
            "abstention_quotas", sa.Numeric(precision=20, scale=6), nullable=True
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
        sa.ForeignKeyConstraint(
            ["candidate_user_id"],
            ["users.id"],
            name="fund_assemblies_candidate_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["convener_user_id"],
            ["users.id"],
            name="fund_assemblies_convener_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            name="fund_assemblies_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["partner_fund_id"],
            ["funds.id"],
            name="fund_assemblies_partner_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["previous_manager_user_id"],
            ["users.id"],
            name="fund_assemblies_previous_manager_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_assemblies_pkey"),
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
        sa.Column("quantity", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("max_price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("bought", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("paid", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("state", sa.Text(), nullable=False),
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
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("share", sa.Numeric(precision=7, scale=6), nullable=True),
        sa.ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            name="fund_comanager_events_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fund_comanager_events_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_comanager_events_pkey"),
    )
    op.create_table(
        "fund_comanagers",
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("share", sa.Numeric(precision=7, scale=6), nullable=False),
        sa.Column("pending_share", sa.Numeric(precision=7, scale=6), nullable=True),
        sa.Column("pending_from", sa.Date(), nullable=True),
        sa.Column("invited_on", sa.Date(), nullable=False),
        sa.Column("since", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            name="fund_comanagers_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fund_comanagers_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("fund_id", "user_id", name="fund_comanagers_pkey"),
    )
    op.create_table(
        "fund_days",
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("nav", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("quotas", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("traded_quantity", sa.Numeric(precision=20, scale=6), nullable=False),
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
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("buyer_user_id", sa.Integer(), nullable=False),
        sa.Column("quotas", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("offered_on", sa.Date(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("settled_on", sa.Date(), nullable=True),
        sa.ForeignKeyConstraint(
            ["buyer_user_id"],
            ["users.id"],
            name="fund_directed_issuances_buyer_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            name="fund_directed_issuances_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_directed_issuances_pkey"),
    )
    op.create_table(
        "fund_distributions",
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("data_com", sa.Date(), nullable=False),
        sa.Column("realized_profit", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("rate", sa.Numeric(precision=8, scale=6), nullable=False),
        sa.Column("quotas", sa.Numeric(precision=20, scale=6), nullable=False),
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
        sa.PrimaryKeyConstraint("fund_id", "data_com", name="fund_distributions_pkey"),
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
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("announced_on", sa.Date(), nullable=False),
        sa.Column("quotas", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("preference_ends_on", sa.Date(), nullable=False),
        sa.Column("ends_on", sa.Date(), nullable=False),
        sa.Column("sold", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("closed_on", sa.Date(), nullable=True),
        sa.Column("book_price", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            name="fund_issuances_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_issuances_pkey"),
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
        sa.Column("portfolio_id", sa.BigInteger(), nullable=False),
        sa.Column("quantity", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("reserved_on", sa.Date(), nullable=False),
        sa.CheckConstraint(
            "quantity > 0", name="state_offer_reservations_quantity_check"
        ),
        sa.ForeignKeyConstraint(
            ["portfolio_id"],
            ["portfolios.id"],
            name="state_offer_reservations_portfolio_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["state_company_id"],
            ["state_companies.id"],
            name="state_offer_reservations_state_company_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "state_company_id", "portfolio_id", name="state_offer_reservations_pkey"
        ),
    )
    op.create_table(
        "strategy_log",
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
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("fund_id", sa.BigInteger(), nullable=True),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("strategy_key", sa.Text(), nullable=True),
        sa.Column("params", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("action", sa.Text(), nullable=True),
        sa.Column("ticker", sa.Text(), nullable=True),
        sa.Column("asset_uuid", sa.Uuid(), nullable=True),
        sa.Column("asset_name", sa.Text(), nullable=True),
        sa.Column("quantity", sa.Numeric(precision=20, scale=8), nullable=True),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=True),
        sa.Column("order_type", sa.Text(), nullable=True),
        sa.Column("order_id", sa.Text(), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("status", sa.Text(), nullable=True),
        sa.Column("detail", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            name="strategy_log_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["simulation_id"],
            ["simulations.id"],
            name="strategy_log_simulation_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="strategy_log_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="strategy_log_pkey"),
    )
    op.create_index(
        "strategy_log_order_idx",
        "strategy_log",
        ["simulation_id", "order_id"],
        unique=False,
    )
    op.create_index(
        "strategy_log_user_idx",
        "strategy_log",
        ["simulation_id", "user_id", "event_date"],
        unique=False,
    )
    op.create_table(
        "fund_assembly_votes",
        sa.Column("assembly_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("in_favor", sa.Boolean(), nullable=False),
        sa.Column("voted_on", sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(
            ["assembly_id"],
            ["fund_assemblies.id"],
            name="fund_assembly_votes_assembly_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fund_assembly_votes_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "assembly_id", "user_id", name="fund_assembly_votes_pkey"
        ),
    )
    op.create_table(
        "fund_issuance_rights",
        sa.Column("issuance_id", sa.BigInteger(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("rights", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("bought", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.ForeignKeyConstraint(
            ["issuance_id"],
            ["fund_issuances.id"],
            name="fund_issuance_rights_issuance_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fund_issuance_rights_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint(
            "issuance_id", "user_id", name="fund_issuance_rights_pkey"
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
        sa.Column("fund_id", sa.BigInteger(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("buyer_user_id", sa.Integer(), nullable=True),
        sa.Column("quotas", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("price", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("issuance_id", sa.BigInteger(), nullable=True),
        sa.ForeignKeyConstraint(
            ["buyer_user_id"],
            ["users.id"],
            name="fund_offer_sales_buyer_user_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["fund_id"],
            ["funds.id"],
            name="fund_offer_sales_fund_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["issuance_id"],
            ["fund_issuances.id"],
            name="fund_offer_sales_issuance_id_fkey",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="fund_offer_sales_pkey"),
    )


def downgrade() -> None:
    op.drop_table("fund_offer_sales")
    op.drop_table("fund_issuance_rights")
    op.drop_table("fund_assembly_votes")
    op.drop_index("strategy_log_user_idx", table_name="strategy_log")
    op.drop_index("strategy_log_order_idx", table_name="strategy_log")
    op.drop_table("strategy_log")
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
    op.drop_table("stock_price_history")
    op.drop_table("stock_corporate_event")
    op.drop_table("state_owned_stocks")
    op.drop_table("state_companies")
    op.drop_table("funds")
    op.drop_index("event_equity_simulation_portfolio_idx", table_name="event_equity")
    op.drop_table("event_equity")
    op.drop_index(
        "event_cashflow_simulation_portfolio_idx", table_name="event_cashflow"
    )
    op.drop_table("event_cashflow")
    op.drop_table("stock")
    op.drop_table("sovereign_funds")
    op.drop_table("snapshots")
    op.drop_index(
        "real_estate_properties_player_idx", table_name="real_estate_properties"
    )
    op.drop_table("real_estate_properties")
    op.drop_table("profession_states")
    op.drop_table("profession_periods")
    op.drop_index(
        "event_fixed_income_simulation_portfolio_idx", table_name="event_fixed_income"
    )
    op.drop_table("event_fixed_income")
    op.drop_index("event_credit_simulation_portfolio_idx", table_name="event_credit")
    op.drop_table("event_credit")
    op.drop_index("summaries_simulation_user_idx", table_name="summaries")
    op.drop_table("summaries")
    op.drop_table("sovereign_fund_flows")
    op.drop_table("simulation_players")
    op.drop_table("segments")
    op.drop_table("portfolios")
    op.drop_index("news_simulation_date_idx", table_name="news")
    op.drop_table("news")
    op.drop_table("last_simulation_settings")
    op.drop_index(
        "house_recommendations_simulation_month_idx", table_name="house_recommendations"
    )
    op.drop_table("house_recommendations")
    op.drop_index("government_event_simulation_id_idx", table_name="government_event")
    op.drop_table("government_event")
    op.drop_table("fixed_income_asset")
    op.drop_index("chart_drawings_player_ticker_idx", table_name="chart_drawings")
    op.drop_table("chart_drawings")
    op.drop_table("candle_challenge_stats")
    op.drop_table("achievements")
    op.drop_table("achievement_progress")
    op.drop_index(
        "users_nickname_key", table_name="users", postgresql_where=sa.text("NOT is_bot")
    )
    op.drop_table("users")
    op.drop_table("ticker_profile")
    op.drop_table("simulations")
    op.drop_table("sectors")
    op.drop_index("preset_name_lower_key", table_name="preset")
    op.drop_table("preset")
    op.drop_table("import_settings")
    op.drop_table("generated_future")
    op.drop_table("fetch_log")
    op.drop_table("economic_indicator_history")
    # Os ENUM nativos do Postgres sobrevivem ao drop das tabelas que os usam
    for enum_name in (
        "asset_class",
        "asset_origin",
        "corporate_event_kind",
        "credit_grade",
        "credit_prepayment_mode",
        "currency",
        "data_origin",
        "indicator_series",
        "investment_type",
        "rate_type",
        "summary_kind",
    ):
        sa.Enum(name=enum_name).drop(op.get_bind())
