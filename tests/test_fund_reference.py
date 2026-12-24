"""A referência da cota: o prêmio do desempenho, o ágio da foto, os dois públicos da sobra e a fração dela que o formador de mercado compra."""

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.core.enum import FundAudience, FundAudienceDrag
from backend.core.fund_reference import (
    NEUTRAL_AUDIENCES,
    FundAudiences,
    FundReference,
    GrowthCosts,
    IncomeRecord,
    income_share,
    maker_attractiveness,
    maker_leftover,
    performance_premium,
    share_of_cap,
)

FREE = GrowthCosts(management_fee=0.0, performance_fee=0.0, distribution=0.0)
AT_CAPS = GrowthCosts(management_fee=1.0, performance_fee=1.0, distribution=1.0)
# Doze meses pagos com o rendimento do CDI: o fator de renda no máximo
FULL_INCOME = IncomeRecord(months=12, paid_months=12, paid_yield=0.10, cdi=0.10)
NO_INCOME = IncomeRecord(months=12, paid_months=0, paid_yield=0.0, cdi=0.10)


def reference(
    performance: float = 0.0,
    book_price: float | None = None,
    audiences: FundAudiences = NEUTRAL_AUDIENCES,
) -> FundReference:
    return FundReference(100.0, performance, 100.0, True, book_price, audiences)


def test_performance_premium_is_twice_the_performance_limited_to_twenty_percent():
    assert performance_premium(0.03) == pytest.approx(0.06)
    assert performance_premium(0.50) == 0.20
    assert performance_premium(-0.50) == -0.20


def test_premium_is_the_photo_over_the_nav_minus_one():
    assert reference(book_price=110.0).premium == pytest.approx(0.10)
    assert reference(book_price=90.0).premium == pytest.approx(-0.10)


def test_a_quota_without_photo_has_no_premium():
    assert reference().premium == 0.0


def test_attractiveness_is_the_larger_of_the_performance_premium_and_the_premium():
    # Desempenho de 3 pontos dá 6%; o ágio de 10% é maior
    assert maker_attractiveness(reference(0.03, 110.0)) == pytest.approx(0.10)
    # Desempenho de 8 pontos dá 16%; o ágio de 10% é menor
    assert maker_attractiveness(reference(0.08, 110.0)) == pytest.approx(0.16)
    # Com deságio e desempenho acima do CDI, vale o desempenho
    assert maker_attractiveness(reference(0.02, 95.0)) == pytest.approx(0.04)


@pytest.mark.parametrize("performance", [0.0, -0.02])
def test_without_performance_above_the_cdi_the_premium_attracts_nothing(performance):
    fund = reference(performance, 130.0)

    assert maker_attractiveness(fund) == 0.0
    assert maker_leftover(Decimal(200), fund) == 0
    assert fund.attracts == []


def test_with_neutral_audiences_the_maker_takes_attractiveness_over_the_limit():
    # 10% de atratividade, sobre o limite de 20%, leva metade da sobra
    assert maker_leftover(Decimal(200), reference(0.05)) == 100
    assert maker_leftover(Decimal(200), reference(0.025)) == 50


def test_the_maker_takes_whole_quotas_rounded_down():
    assert maker_leftover(Decimal(7), reference(0.05)) == 3


def test_the_maker_takes_at_most_the_whole_leftover():
    assert maker_leftover(Decimal(200), reference(0.10)) == 200
    assert maker_leftover(Decimal(200), reference(0.50)) == 200


def test_both_audiences_satisfied_buy_the_whole_leftover():
    """Prêmio de 14% vezes o fator 1,5 passa do limite de 20% nas duas partes."""
    fund = reference(0.07, audiences=FundAudiences(0.5, FULL_INCOME, FREE))

    assert maker_leftover(Decimal(200), fund) == 200


def test_each_audience_buys_at_most_its_part_of_the_leftover():
    """Renda com fator 1,5 enche a parte dela (100 cotas); crescimento com 0,5 leva um terço da dele."""
    fund = reference(0.07, audiences=FundAudiences(0.5, FULL_INCOME, AT_CAPS))

    # 0,5 x min(1; 14% x 1,5 / 20%) + 0,5 x (14% x 0,5 / 20%) = 0,5 + 0,175
    assert maker_leftover(Decimal(200), fund) == 135


@pytest.mark.parametrize(
    ("selic", "share"),
    [(0.0, 0.65), (0.02, 0.65), (0.08, 0.50), (0.14, 0.35), (0.20, 0.35)],
)
def test_the_income_audience_has_more_of_the_money_with_a_low_selic(selic, share):
    assert income_share(selic) == pytest.approx(share)


def test_a_fee_weighs_as_a_fraction_of_the_room_cap():
    assert share_of_cap(Decimal("0.01"), Decimal("0.02")) == 0.5
    assert share_of_cap(Decimal("0.02"), Decimal("0.02")) == 1.0
    assert share_of_cap(Decimal("0.02"), Decimal("0.01")) == 1.0
    assert share_of_cap(Decimal(0), Decimal(0)) == 0.0


def test_the_growth_factor_goes_from_half_at_the_caps_to_one_and_a_half_for_free():
    assert FREE.factor == 1.5
    assert AT_CAPS.factor == 0.5
    assert GrowthCosts(0.5, 0.5, 0.5).factor == 1.0


def test_the_income_factor_goes_from_half_without_payment_to_one_and_a_half():
    assert NO_INCOME.factor == 0.5
    assert FULL_INCOME.factor == 1.5
    # Rendimento acima do CDI não passa do teto
    assert IncomeRecord(12, 12, 0.30, 0.10).factor == 1.5
    # Metade do CDI pago em todos os meses
    assert IncomeRecord(12, 12, 0.05, 0.10).factor == pytest.approx(1.0)


def test_the_income_factor_waits_for_the_third_closed_month():
    assert IncomeRecord(2, 0, 0.0, 0.02).factor == 1.0
    assert IncomeRecord(3, 0, 0.0, 0.03).factor == 0.5
    assert IncomeRecord(3, 3, 0.03, 0.03).factor == 1.5


def test_a_month_without_payment_lowers_the_income_factor():
    every_month = IncomeRecord(12, 12, 0.10, 0.10)
    one_missed = IncomeRecord(12, 11, 0.10, 0.10)

    assert every_month.factor == 1.5
    assert one_missed.factor == pytest.approx(0.5 + 11 / 12)


def test_with_a_zero_cdi_any_payment_is_the_whole_yield():
    assert IncomeRecord(3, 3, 0.01, 0.0).factor == 1.5
    assert IncomeRecord(3, 0, 0.0, 0.0).factor == 0.5


@pytest.mark.parametrize(
    ("costs", "income", "attracts"),
    [
        (FREE, NO_INCOME, [FundAudience.GROWTH]),
        (AT_CAPS, FULL_INCOME, [FundAudience.INCOME]),
        (
            GrowthCosts(0.5, 0.5, 0.5),
            IncomeRecord(),
            [FundAudience.INCOME, FundAudience.GROWTH],
        ),
    ],
)
def test_the_quota_attracts_the_audience_with_the_larger_factor(
    costs, income, attracts
):
    fund = reference(0.05, audiences=FundAudiences(0.5, income, costs))

    assert fund.attracts == attracts


@pytest.mark.parametrize(
    ("costs", "drag"),
    [
        (GrowthCosts(1.0, 0.5, 0.9), FundAudienceDrag.MANAGEMENT_FEE),
        (GrowthCosts(0.5, 1.0, 0.9), FundAudienceDrag.PERFORMANCE_FEE),
        (GrowthCosts(0.5, 0.5, 0.9), FundAudienceDrag.DISTRIBUTION),
        (GrowthCosts(1.0, 1.0, 1.0), FundAudienceDrag.MANAGEMENT_FEE),
    ],
)
def test_what_repels_the_growth_audience_is_the_largest_cost(costs, drag):
    audiences = FundAudiences(0.5, IncomeRecord(), costs)

    assert audiences.drag(FundAudience.GROWTH) is drag


@pytest.mark.parametrize(
    ("income", "drag"),
    [
        (IncomeRecord(2, 2, 0.02, 0.02), FundAudienceDrag.SHORT_HISTORY),
        (IncomeRecord(12, 4, 0.08, 0.10), FundAudienceDrag.MISSED_MONTHS),
        (IncomeRecord(12, 12, 0.02, 0.10), FundAudienceDrag.LOW_YIELD),
        (IncomeRecord(12, 11, 0.02, 0.10), FundAudienceDrag.LOW_YIELD),
    ],
)
def test_what_repels_the_income_audience_is_the_record_that_weighs_more(income, drag):
    audiences = FundAudiences(0.5, income, FREE)

    assert audiences.drag(FundAudience.INCOME) is drag


def test_with_the_same_performance_fees_separate_what_the_growth_audience_buys():
    """Só com o público de crescimento, prêmio de 10% e distribuição de 95%."""
    cheap = FundAudiences(0.0, IncomeRecord(), GrowthCosts(0.0, 0.0, 0.95))
    dear = FundAudiences(0.0, IncomeRecord(), GrowthCosts(1.0, 1.0, 0.95))

    assert maker_leftover(Decimal(1000), reference(0.05, audiences=cheap)) == 591
    assert maker_leftover(Decimal(1000), reference(0.05, audiences=dear)) == 258


def test_with_the_same_performance_distribution_separates_what_the_income_audience_buys():
    """Só com o público de renda e prêmio de 10%: quem paga todo mês o CDI e quem retém."""
    pays = FundAudiences(1.0, FULL_INCOME, FREE)
    keeps = FundAudiences(1.0, NO_INCOME, FREE)

    assert maker_leftover(Decimal(1000), reference(0.05, audiences=pays)) == 750
    assert maker_leftover(Decimal(1000), reference(0.05, audiences=keeps)) == 250
