"""add integrity checks

Revision ID: c72dc6764684
Revises: f2c6a9d4b837
Create Date: 2026-12-11 22:09:26.498702
"""

from __future__ import annotations

from collections.abc import Sequence

from alembic import op

revision: str = "c72dc6764684"
down_revision: str | Sequence[str] | None = "f2c6a9d4b837"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


_CHECKS = (
    ("event_cashflow_quantity_check", "event_cashflow", "quantity > 0"),
    (
        "event_equity_quantity_by_type_check",
        "event_equity",
        "quantity > 0 OR (event_type = 'SPLIT' AND quantity <> 0 AND price = 0)",
    ),
    ("event_equity_impact_factor_check", "event_equity", "impact_factor > 0"),
    ("event_fixed_income_amount_check", "event_fixed_income", "amount > 0"),
    (
        "loans_terms_check",
        "loans",
        "principal > 0 AND term_months > 0 AND annual_rate >= 0",
    ),
    ("strategy_logs_quantity_check", "strategy_logs", "quantity >= 0"),
    (
        "house_recommendations_prices_check",
        "house_recommendations",
        "price > 0 AND target > 0",
    ),
    (
        "funds_rates_check",
        "funds",
        "management_fee BETWEEN 0 AND 1 AND performance_fee BETWEEN 0 AND 1 AND distribution_rate BETWEEN 0 AND 1 AND pending_management_fee BETWEEN 0 AND 1 AND pending_performance_fee BETWEEN 0 AND 1 AND pending_distribution_rate BETWEEN 0 AND 1 AND leave_heir_share BETWEEN 0 AND 1",
    ),
    (
        "funds_balances_check",
        "funds",
        "quotas >= 0 AND maker_quotas >= 0 AND management_fee_payable >= 0 AND performance_fee_payable >= 0",
    ),
    (
        "funds_pending_check",
        "funds",
        "(pending_from IS NULL) = (num_nonnulls(pending_management_fee, pending_performance_fee, pending_distribution_rate) = 0)",
    ),
    (
        "funds_high_water_mark_check",
        "funds",
        "(high_water_mark IS NULL) = (high_water_mark_on IS NULL)",
    ),
    (
        "funds_leave_check",
        "funds",
        "(leave_manager_player_id IS NULL) = (leave_heir_share IS NULL)",
    ),
    (
        "funds_merge_check",
        "funds",
        "(merged_into_fund_id IS NULL) = (merged_on IS NULL) AND merged_into_fund_id <> id",
    ),
    ("fund_distributions_rate_check", "fund_distributions", "rate BETWEEN 0 AND 1"),
    ("fund_offer_sales_values_check", "fund_offer_sales", "quotas > 0 AND price > 0"),
    ("fund_issuances_values_check", "fund_issuances", "quotas > 0 AND price > 0"),
    ("fund_buybacks_values_check", "fund_buybacks", "quantity > 0 AND max_price > 0"),
    (
        "fund_assemblies_closed_by_status_check",
        "fund_assemblies",
        "(closed_on IS NULL) = (status IN ('INVITED', 'VOTING'))",
    ),
    (
        "fund_assemblies_score_check",
        "fund_assemblies",
        "num_nonnulls(in_favor_quotas, against_quotas, abstention_quotas) IN (0, 3)",
    ),
    (
        "fund_comanagers_share_check",
        "fund_comanagers",
        "share BETWEEN 0 AND 1 AND pending_share BETWEEN 0 AND 1 AND (pending_from IS NULL OR pending_share IS NOT NULL)",
    ),
    (
        "fund_comanagers_since_by_status_check",
        "fund_comanagers",
        "(since IS NULL) = (status = 'INVITED')",
    ),
    (
        "state_companies_government_share_check",
        "state_companies",
        "government_share BETWEEN 0 AND 1",
    ),
)

# O alvo de venda passa a ser no máximo a metade da mínima entre a emissão e o prazo,
# a mesma janela do relatório; o desfecho gravado continua valendo, porque o alvo
# segue abaixo dessa mínima
_FIX_SELL_TARGETS = """
UPDATE house_recommendations r
SET target = GREATEST(
    0.01,
    COALESCE(
        (
            SELECT round((min(h.low) / 2)::numeric, 2)
            FROM stock_price_history h
            WHERE h.stock_id = r.stock_id
              AND h.price_date > r.issued_on
              AND h.price_date <= r.deadline
              AND h.simulation_id IS NOT DISTINCT FROM (
                  SELECT max(c.simulation_id)
                  FROM stock_price_history c
                  WHERE c.stock_id = r.stock_id AND c.simulation_id = r.simulation_id
              )
        ),
        round(r.price / 2, 2)
    )
)
WHERE r.target <= 0
"""


def upgrade() -> None:
    op.drop_constraint(
        op.f("fund_assemblies_partner_fund_id_fkey"),
        "fund_assemblies",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "fund_assemblies_partner_fund_fkey",
        "fund_assemblies",
        "funds",
        ["simulation_id", "partner_fund_id"],
        ["simulation_id", "id"],
        onupdate="CASCADE",
    )
    op.drop_constraint(
        op.f("funds_merged_into_fund_id_fkey"), "funds", type_="foreignkey"
    )
    op.create_foreign_key(
        "funds_merged_into_fund_fkey",
        "funds",
        "funds",
        ["simulation_id", "merged_into_fund_id"],
        ["simulation_id", "id"],
        onupdate="CASCADE",
    )
    op.execute(_FIX_SELL_TARGETS)
    for name, table, condition in _CHECKS:
        op.create_check_constraint(name, table, condition)


def downgrade() -> None:
    for name, table, _ in _CHECKS:
        op.drop_constraint(name, table, type_="check")
    op.drop_constraint("funds_merged_into_fund_fkey", "funds", type_="foreignkey")
    op.create_foreign_key(
        op.f("funds_merged_into_fund_id_fkey"),
        "funds",
        "funds",
        ["merged_into_fund_id"],
        ["id"],
        onupdate="CASCADE",
        ondelete="SET NULL",
    )
    op.drop_constraint(
        "fund_assemblies_partner_fund_fkey", "fund_assemblies", type_="foreignkey"
    )
    op.create_foreign_key(
        op.f("fund_assemblies_partner_fund_id_fkey"),
        "fund_assemblies",
        "funds",
        ["partner_fund_id"],
        ["id"],
        onupdate="CASCADE",
        ondelete="SET NULL",
    )
