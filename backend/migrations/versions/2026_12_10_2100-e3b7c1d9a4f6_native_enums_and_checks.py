"""native enums and checks

Revision ID: e3b7c1d9a4f6
Revises: d0a5b1e8f6c4
Create Date: 2026-12-10 21:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "e3b7c1d9a4f6"
down_revision: str | Sequence[str] | None = "d0a5b1e8f6c4"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Os tipos nativos, com os valores como estavam no models quando a migration foi escrita
TYPES: dict[str, tuple[str, ...]] = {
    "player_color": (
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
    ),
    "cashflow_event_type": (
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
    ),
    "life_event": (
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
    ),
    "profession": (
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
    ),
    "profession_action": (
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
    ),
    "equity_event_type": (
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
    ),
    "fixed_income_event_type": ("BUY", "REDEEM", "TRANSFER_IN", "TRANSFER_OUT"),
    "loan_kind": ("CREDIT", "PAYROLL"),
    "credit_event_type": (
        "CONTRACT",
        "INSTALLMENT_PAID",
        "INSTALLMENT_LATE",
        "OVERDUE_PAID",
        "PREPAYMENT",
        "PAYOFF",
        "PAYROLL_CONTRACT",
        "PAYROLL_INSTALLMENT",
    ),
    "government_event_type": (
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
    ),
    "strategy_log_kind": (
        "order",
        "enabled",
        "switched",
        "params",
        "disabled",
        "error",
        "error_seen",
        "resumed",
    ),
    "strategy_key": (
        "buy_and_hold",
        "cdi_100",
        "target_rebalance",
        "moving_average_cross",
        "rsi",
        "volume_breakout",
        "momentum_12m",
        "fund_quotas",
        "state_companies",
    ),
    "strategy_action": (
        "buy",
        "sell",
        "cancel",
        "invest",
        "redeem",
        "take_loan",
        "prepay_loan",
        "payoff_loan",
        "pay_overdue",
    ),
    "order_type": ("market", "limit", "stop", "stop_limit"),
    "strategy_order_status": ("executed", "partial", "open", "canceled", "refused"),
    "achievement_code": (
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
    ),
    "drawing_kind": (
        "trend",
        "horizontal",
        "channel",
        "rectangle",
        "fibonacci",
        "text",
    ),
    "news_type": (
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
    ),
    "order_action": ("buy", "sell"),
    "house_result": ("hit", "miss"),
    "fund_buyback_state": ("open", "done", "canceled"),
    "fund_assembly_agenda": ("REPLACE_MANAGER", "FEE_INCREASE", "MERGE"),
    "fund_assembly_status": (
        "INVITED",
        "VOTING",
        "REPLACED",
        "KEPT",
        "APPROVED",
        "REJECTED",
        "DECLINED",
        "EXPIRED",
        "CANCELLED",
    ),
    "fund_comanager_status": ("INVITED", "ACTIVE"),
    "fund_comanager_event_kind": ("joined", "left"),
    "fund_directed_issuance_status": (
        "OFFERED",
        "ACCEPTED",
        "DECLINED",
        "EXPIRED",
        "CANCELLED",
    ),
    "state_lever": ("FUEL", "ENERGY", "BANK"),
    "state_company_origin": ("IMPORTED", "FOUNDED"),
    "state_company_size": ("SMALL", "MEDIUM", "LARGE"),
    "state_company_status": ("ACTIVE", "PRIVATIZING", "PRIVATIZED"),
    "sovereign_flow_kind": ("CONTRIBUTION", "SALE", "DIVIDEND"),
    "property_size": ("STUDIO", "TWO_BEDROOM", "HOUSE"),
    "property_status": ("RENTED", "VACANT", "SELLING", "SOLD"),
}

# As colunas de texto que viram o tipo nativo: (tabela, coluna, tipo)
COLUMNS: tuple[tuple[str, str, str], ...] = (
    ("players", "color", "player_color"),
    ("event_cashflow", "event_type", "cashflow_event_type"),
    ("event_cashflow", "covered_type", "cashflow_event_type"),
    ("event_equity", "event_type", "equity_event_type"),
    ("event_fixed_income", "event_type", "fixed_income_event_type"),
    ("loans", "kind", "loan_kind"),
    ("event_credit", "event_type", "credit_event_type"),
    ("government_event", "event_type", "government_event_type"),
    ("strategy_log", "kind", "strategy_log_kind"),
    ("strategy_log", "strategy_key", "strategy_key"),
    ("strategy_log", "action", "strategy_action"),
    ("strategy_log", "order_type", "order_type"),
    ("strategy_log", "status", "strategy_order_status"),
    ("achievements", "code", "achievement_code"),
    ("achievement_progress", "code", "achievement_code"),
    ("chart_drawings", "kind", "drawing_kind"),
    ("news", "news_type", "news_type"),
    ("house_recommendations", "side", "order_action"),
    ("house_recommendations", "result", "house_result"),
    ("fund_buybacks", "state", "fund_buyback_state"),
    ("fund_assemblies", "agenda", "fund_assembly_agenda"),
    ("fund_assemblies", "status", "fund_assembly_status"),
    ("fund_comanagers", "status", "fund_comanager_status"),
    ("fund_comanager_events", "kind", "fund_comanager_event_kind"),
    ("fund_directed_issuances", "status", "fund_directed_issuance_status"),
    ("state_owned_stocks", "lever", "state_lever"),
    ("state_companies", "origin", "state_company_origin"),
    ("state_companies", "lever", "state_lever"),
    ("state_companies", "size", "state_company_size"),
    ("state_companies", "status", "state_company_status"),
    ("sovereign_fund_flows", "kind", "sovereign_flow_kind"),
    ("profession_periods", "profession", "profession"),
    ("real_estate_properties", "size", "property_size"),
    ("real_estate_properties", "status", "property_status"),
)

# As regras novas: nome, tabela e a expressão como o models a escreve
CHECKS: tuple[tuple[str, str, str], ...] = (
    (
        "event_cashflow_quantity_by_type_check",
        "event_cashflow",
        "(quantity IS NOT NULL) = (event_type IN ('FUND_BUYBACK', 'FUND_SUBSCRIPTION', 'ORDER_RESERVE', 'ORDER_RESERVE_REFUND', 'SPLIT_FRACTION_SALE', 'STOCK_BUY', 'STOCK_BUY_FORCED', 'STOCK_COVER', 'STOCK_SELL', 'STOCK_SELL_FORCED', 'STOCK_SHORT_SELL'))",
    ),
    (
        "event_cashflow_profession_by_type_check",
        "event_cashflow",
        "(profession IS NOT NULL) = (event_type IN ('PROFESSION_SWITCHED'))",
    ),
    (
        "event_cashflow_covered_type_by_type_check",
        "event_cashflow",
        "(covered_type IS NOT NULL) = (event_type IN ('FIXED_INCOME_AUTO_REDEEM'))",
    ),
    (
        "event_cashflow_profession_action_by_type_check",
        "event_cashflow",
        "(profession_action IS NOT NULL) = (event_type IN ('PROFESSION_ACTION', 'PROFESSION_EXPENSE'))",
    ),
    (
        "event_cashflow_stock_by_type_check",
        "event_cashflow",
        "(stock_id IS NOT NULL) = (event_type IN ('DIVIDEND', 'FUND_BUYBACK', 'FUND_SUBSCRIPTION', 'LEVERAGE_COLLATERAL_LOCK', 'LEVERAGE_COLLATERAL_RELEASE', 'LEVERAGE_FI_BLOCK', 'LEVERAGE_FI_UNBLOCK', 'LEVERAGE_FORCED_BUYBACK', 'LEVERAGE_FORCED_SALE', 'LEVERAGE_LOAN_CAPITALIZED', 'LEVERAGE_LOAN_PAYMENT', 'LEVERAGE_LOAN_PROCEEDS', 'MARGIN_INTEREST', 'ORDER_RESERVE', 'ORDER_RESERVE_REFUND', 'SHORT_DIVIDEND_PAID', 'SHORT_RENTAL_INCOME', 'SHORT_RENTAL_PAID', 'SPLIT_FRACTION_SALE', 'STOCK_BUY', 'STOCK_BUY_FORCED', 'STOCK_COVER', 'STOCK_SELL', 'STOCK_SELL_FORCED', 'STOCK_SHORT_SELL'))",
    ),
    (
        "event_cashflow_life_event_by_type_check",
        "event_cashflow",
        "(life_event IS NOT NULL) = (event_type IN ('UNEXPECTED_EXPENSE', 'UNEXPECTED_INCOME'))",
    ),
    (
        "event_cashflow_property_by_action_check",
        "event_cashflow",
        "((property_id IS NOT NULL) = (profession_action IS NOT NULL AND profession_action IN ('property_bought', 'property_readjusted', 'property_rented', 'property_sold', 'property_vacated'))) AND ((property_rent IS NOT NULL) = (profession_action IS NOT NULL AND profession_action IN ('property_bought', 'property_readjusted', 'property_rented', 'property_vacated'))) AND ((igpm_rate IS NOT NULL) = (profession_action IS NOT NULL AND profession_action IN ('property_readjusted')))",
    ),
    (
        "event_credit_installment_by_type_check",
        "event_credit",
        "(installment_number IS NOT NULL) = (event_type IN ('INSTALLMENT_LATE', 'INSTALLMENT_PAID', 'OVERDUE_PAID', 'PAYROLL_INSTALLMENT'))",
    ),
    (
        "event_credit_prepayment_mode_by_type_check",
        "event_credit",
        "(prepayment_mode IS NOT NULL) = (event_type IN ('PREPAYMENT'))",
    ),
    (
        "strategy_log_error_by_kind_check",
        "strategy_log",
        "kind <> 'error' OR (reason IS NOT NULL AND detail IS NOT NULL)",
    ),
    (
        "strategy_log_params_by_kind_check",
        "strategy_log",
        "(kind = 'order' AND (params IS NULL OR (action IS NOT NULL AND action IN ('pay_overdue', 'payoff_loan', 'prepay_loan', 'take_loan')))) OR (kind <> 'order' AND (params IS NOT NULL) = (kind IN ('enabled', 'error', 'params', 'resumed', 'switched')))",
    ),
    (
        "strategy_log_action_by_kind_check",
        "strategy_log",
        "(action IS NOT NULL) = (kind = 'order')",
    ),
    (
        "strategy_log_quantity_by_kind_check",
        "strategy_log",
        "(quantity IS NULL OR kind IN ('disabled', 'enabled', 'switched') OR (kind = 'order' AND action IN ('buy', 'cancel', 'sell'))) AND (quantity IS NOT NULL OR NOT (kind IN ('disabled', 'enabled', 'switched') OR (kind = 'order' AND action IN ('buy', 'sell'))))",
    ),
    (
        "strategy_log_order_columns_by_kind_check",
        "strategy_log",
        "kind = 'order' OR (stock_id IS NULL AND asset_uuid IS NULL AND loan_id IS NULL AND price IS NULL AND order_type IS NULL AND order_id IS NULL)",
    ),
    (
        "strategy_log_key_by_kind_check",
        "strategy_log",
        "(strategy_key IS NOT NULL) = (NOT kind IN ('disabled', 'error_seen'))",
    ),
    (
        "strategy_log_status_by_kind_check",
        "strategy_log",
        "(status IS NOT NULL) = (kind = 'order')",
    ),
    (
        "strategy_log_target_by_action_check",
        "strategy_log",
        "(stock_id IS NULL OR (action IS NOT NULL AND action IN ('buy', 'cancel', 'sell'))) AND (asset_uuid IS NULL OR (action IS NOT NULL AND action IN ('invest', 'redeem'))) AND (loan_id IS NULL OR (action IS NOT NULL AND action IN ('pay_overdue', 'payoff_loan', 'prepay_loan', 'take_loan')))",
    ),
    (
        "house_recommendations_resolution_check",
        "house_recommendations",
        "num_nonnulls(result, result_price, resolved_on) IN (0, 3)",
    ),
    (
        "fund_assemblies_fees_by_agenda_check",
        "fund_assemblies",
        "num_nonnulls(previous_management_fee, previous_performance_fee, proposed_management_fee, proposed_performance_fee) = (CASE WHEN agenda = 'FEE_INCREASE' THEN 4 ELSE 0 END)",
    ),
    (
        "fund_assemblies_partner_by_agenda_check",
        "fund_assemblies",
        "(partner_fund_id IS NOT NULL) = (agenda = 'MERGE')",
    ),
    (
        "fund_assemblies_candidate_by_agenda_check",
        "fund_assemblies",
        "(candidate_player_id IS NOT NULL) = (agenda = 'REPLACE_MANAGER')",
    ),
    (
        "fund_assemblies_shortfall_by_agenda_check",
        "fund_assemblies",
        "merge_shortfall IS NULL OR agenda = 'MERGE'",
    ),
    (
        "fund_comanager_events_share_by_kind_check",
        "fund_comanager_events",
        "(share IS NOT NULL) = (kind = 'joined')",
    ),
    (
        "state_companies_size_by_origin_check",
        "state_companies",
        "(size IS NOT NULL) = (origin = 'FOUNDED')",
    ),
    (
        "state_companies_privatization_by_status_check",
        "state_companies",
        "num_nonnulls(privatized_on, proceeds) = (CASE WHEN status = 'PRIVATIZED' THEN 2 ELSE 0 END)",
    ),
    (
        "state_companies_founding_by_origin_check",
        "state_companies",
        "num_nonnulls(mean_return, seed, founded_on) = (CASE WHEN origin = 'FOUNDED' THEN 3 ELSE 0 END)",
    ),
    (
        "state_companies_offer_by_status_check",
        "state_companies",
        "(offer_opened_on IS NOT NULL) = (status IN ('PRIVATIZED', 'PRIVATIZING'))",
    ),
    (
        "real_estate_properties_sale_due_by_status_check",
        "real_estate_properties",
        "(sale_due IS NOT NULL) = (status = 'SELLING')",
    ),
    (
        "real_estate_properties_vacant_since_by_status_check",
        "real_estate_properties",
        "(vacant_since IS NOT NULL) = (status = 'VACANT')",
    ),
    ("loans_grade_by_kind_check", "loans", "(grade IS NOT NULL) = (kind = 'CREDIT')"),
    (
        "real_estate_properties_sold_on_by_status_check",
        "real_estate_properties",
        "(sold_on IS NOT NULL) = (status = 'SOLD')",
    ),
)

# As regras antigas que saem: uma troca de tipo recria a expressão e a comparação com texto deixa de valer
OLD_CHECKS: tuple[tuple[str, str, str], ...] = (
    ("loans_grade_by_kind_check", "loans", "(grade IS NOT NULL) = (kind = 'CREDIT')"),
    (
        "real_estate_properties_sold_on_by_status_check",
        "real_estate_properties",
        "(sold_on IS NOT NULL) = (status = 'SOLD')",
    ),
    (
        "event_cashflow_property_terms_check",
        "event_cashflow",
        "property_id IS NOT NULL OR (property_rent IS NULL AND igpm_rate IS NULL)",
    ),
)

# A chave do evento de caixa vira três colunas, cada uma no tipo do que guarda
CASHFLOW_KEY_COLUMNS: tuple[tuple[str, str], ...] = (
    ("life_event", "life_event"),
    ("profession", "profession"),
    ("profession_action", "profession_action"),
)


def _require_no_simulations(message: str) -> None:
    has_simulations = op.get_bind().execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM simulations)")
    )
    if has_simulations.scalar():
        raise RuntimeError(message)


def _drop_checks(checks: tuple[tuple[str, str, str], ...]) -> None:
    for name, table, _ in checks:
        op.drop_constraint(name, table, type_="check")


def _create_checks(checks: tuple[tuple[str, str, str], ...]) -> None:
    for name, table, expression in checks:
        op.create_check_constraint(name, table, expression)


def upgrade() -> None:
    _require_no_simulations(
        "A migration dos tipos nativos converte a estrutura e não migra partidas "
        "gravadas: esvazie as partidas antes."
    )
    bind = op.get_bind()

    _drop_checks(OLD_CHECKS)

    for name, values in TYPES.items():
        postgresql.ENUM(*values, name=name).create(bind, checkfirst=False)

    # A chave do evento de caixa dá lugar às três colunas
    op.drop_column("event_cashflow", "life_event_key")
    for column, type_name in CASHFLOW_KEY_COLUMNS:
        op.add_column(
            "event_cashflow",
            sa.Column(column, postgresql.ENUM(name=type_name, create_type=False)),
        )

    # O estado nasce sempre escrito: a coluna deixa de ter padrão
    op.alter_column("state_companies", "status", server_default=None)
    for table, column, type_name in COLUMNS:
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN {column} "
            f"TYPE {type_name} USING {column}::{type_name}"
        )

    _create_checks(CHECKS)


def downgrade() -> None:
    _require_no_simulations(
        "A volta dos tipos nativos para texto converte a estrutura e não migra "
        "partidas gravadas: esvazie as partidas antes."
    )
    bind = op.get_bind()

    _drop_checks(CHECKS)

    for table, column, _ in COLUMNS:
        op.execute(
            f"ALTER TABLE {table} ALTER COLUMN {column} TYPE text USING {column}::text"
        )
    op.alter_column("state_companies", "status", server_default=sa.text("'ACTIVE'"))

    for column, _ in CASHFLOW_KEY_COLUMNS:
        op.drop_column("event_cashflow", column)
    op.add_column("event_cashflow", sa.Column("life_event_key", sa.Text()))

    for name, values in reversed(TYPES.items()):
        postgresql.ENUM(*values, name=name).drop(bind, checkfirst=False)

    _create_checks(OLD_CHECKS)
