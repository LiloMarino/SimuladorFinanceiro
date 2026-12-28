"""Os marcos das empresas que as conquistas leem: o caso exato de cada um e o que fica um
passo abaixo dele."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from backend.core.dto.company import CompanyMonthDTO
from backend.core.enum import (
    AchievementCategory,
    AchievementCode,
    CompanySalesLimit,
    CompanySector,
)
from backend.features.achievements.catalog import BY_CODE, CATALOG
from backend.features.achievements.company_facts import (
    NO_COMPANY_FACTS,
    CompanyFacts,
    CompanyRecord,
    OwnDebenture,
    company_facts,
    lead_streak,
    paid_at_maturity,
    profitable_recession_year,
    recession_months,
)
from backend.features.achievements.metrics import METRICS, Context, Sources
from backend.features.economy.growth import MacroMonth

RETAIL = CompanySector.RETAIL
ZERO = Decimal(0)
# A fatia que deixa a empresa sozinha no setor acima do maior concorrente do computador
LEADS = Decimal("0.32")
TRAILS = Decimal("0.30")


def month(day: date, profit: str = "0") -> CompanyMonthDTO:
    return CompanyMonthDTO(
        month=day,
        produced=0,
        sold=0,
        stock_units=0,
        price=ZERO,
        material_cost_per_unit=ZERO,
        revenue=ZERO,
        cost_of_goods=ZERO,
        quality_cost=ZERO,
        depreciation=ZERO,
        interest=ZERO,
        fines=ZERO,
        severance=ZERO,
        tax=ZERO,
        payout=ZERO,
        profit=Decimal(profit),
        cash_change=ZERO,
        equity=ZERO,
        market_share=ZERO,
        limit=CompanySalesLimit.DEMAND,
    )


def months_from(year: int, first: int, count: int) -> list[date]:
    """`count` meses seguidos a partir de `first` de `year`, no dia 1º."""
    return [
        date(year + (first - 1 + i) // 12, (first - 1 + i) % 12 + 1, 1)
        for i in range(count)
    ]


def led(shares: list[Decimal]) -> CompanyRecord:
    """A empresa 1, sozinha no varejo, com a fatia de cada mês a partir de jan/2010."""
    days = months_from(2010, 1, len(shares))
    return CompanyRecord(
        company_id=1,
        sector=RETAIL,
        months=[month(day) for day in days],
        sector_shares={
            day: {1: share} for day, share in zip(days, shares, strict=True)
        },
    )


def macro(year: int, first: int, *growths: str) -> list[MacroMonth]:
    return [
        cast(
            MacroMonth,
            SimpleNamespace(month_end=day.replace(day=28), growth=Decimal(growth)),
        )
        for day, growth in zip(
            months_from(year, first, len(growths)), growths, strict=True
        )
    ]


# Liderar o setor


def test_twelve_months_in_first_make_a_streak_of_twelve_and_eleven_do_not():
    assert lead_streak(led([LEADS] * 12)) == 12
    assert lead_streak(led([LEADS] * 11)) == 11


def test_a_month_below_the_computer_breaks_the_streak():
    record = led([LEADS] * 6 + [TRAILS] + [LEADS] * 5)

    assert lead_streak(record) == 6


def test_another_company_of_the_room_ahead_breaks_the_streak():
    record = led([LEADS] * 12)
    shares = dict(record.sector_shares)
    shares[date(2010, 7, 1)] = {1: LEADS, 2: LEADS + Decimal("0.01")}

    assert lead_streak(CompanyRecord(1, RETAIL, record.months, shares)) == 6


def test_the_streak_does_not_cross_two_companies_of_the_same_player():
    first = led([LEADS] * 6)
    second = CompanyRecord(
        company_id=2,
        sector=RETAIL,
        months=[month(day) for day in months_from(2010, 7, 6)],
        sector_shares={day: {2: LEADS} for day in months_from(2010, 7, 6)},
    )

    assert company_facts([first, second], frozenset()).lead_streak == 6


# O ano de recessão no lucro


def test_three_negative_months_are_a_recession_and_two_are_not():
    assert recession_months(macro(2015, 3, "-0.01", "-0.01", "0")) == frozenset()
    assert recession_months(macro(2015, 3, "-0.01", "-0.01", "-0.01")) == frozenset(
        months_from(2015, 3, 3)
    )


def year(profits: list[str], first: int = 1) -> CompanyRecord:
    days = months_from(2015, first, len(profits))
    return CompanyRecord(
        company_id=1,
        sector=RETAIL,
        months=[month(day, profit) for day, profit in zip(days, profits, strict=True)],
    )


RECESSION = recession_months(macro(2015, 4, "-0.01", "-0.01", "-0.01", "0.01"))


def test_a_full_year_with_recession_closed_one_cent_above_zero_counts():
    record = year(["1000"] * 11 + ["-10999.99"])

    assert profitable_recession_year(record, RECESSION)


def test_a_year_with_recession_closed_at_zero_does_not_count():
    record = year(["1000"] * 11 + ["-11000"])

    assert not profitable_recession_year(record, RECESSION)


def test_a_profitable_year_without_recession_does_not_count():
    assert not profitable_recession_year(year(["1000"] * 12), frozenset())


def test_a_year_with_eleven_closed_months_does_not_count():
    assert not profitable_recession_year(year(["1000"] * 11, first=2), RECESSION)


# A debênture quitada no vencimento

MATURITY = date(2020, 6, 15)


@pytest.mark.parametrize(
    ("paid_on", "defaulted_on", "expected"),
    [
        (MATURITY, None, True),
        (date(2020, 6, 16), None, True),
        (date(2020, 6, 14), None, False),
        (None, None, False),
        (MATURITY, date(2020, 1, 15), False),
    ],
)
def test_the_debenture_counts_paid_on_the_maturity_without_default(
    paid_on: date | None, defaulted_on: date | None, expected: bool
):
    debenture = OwnDebenture(MATURITY, paid_on, defaulted_on)

    assert paid_at_maturity(debenture) is expected


# O que o jogador somou


def test_who_never_founded_has_no_marks():
    assert company_facts([], frozenset()) == NO_COMPANY_FACTS


def test_founding_is_enough_for_the_first_mark():
    facts = company_facts([CompanyRecord(1, RETAIL)], frozenset())

    assert facts == CompanyFacts(founded=True)


def test_taking_over_a_company_is_not_founding_one():
    record = led([LEADS] * 12)
    taken = CompanyRecord(1, RETAIL, record.months, record.sector_shares, founded=False)

    facts = company_facts([taken], frozenset())

    assert facts == CompanyFacts(founded=False, lead_streak=12)


def context(facts: CompanyFacts, *, enabled: bool = True) -> Context:
    return cast(
        Context,
        SimpleNamespace(
            player_id=1,
            settings=SimpleNamespace(company_enabled=enabled),
            sources=Sources(company_facts=lambda _player_id: facts),
        ),
    )


FACTS = CompanyFacts(
    founded=True,
    lead_streak=12,
    profitable_recession_year=True,
    paid_debenture_at_maturity=True,
)


@pytest.mark.parametrize(
    ("metric", "value"),
    [
        ("founded_company", 1),
        ("company_lead_streak", 12),
        ("company_recession_profit", 1),
        ("company_debenture_paid", 1),
    ],
)
def test_the_metrics_read_the_marks_only_with_the_expansion_on(metric: str, value: int):
    assert METRICS[metric].compute(context(FACTS)) == value
    assert METRICS[metric].compute(context(FACTS, enabled=False)) == 0


# O catálogo

COMPANY_CODES = (
    AchievementCode.FIRST_COMPANY,
    AchievementCode.MARKET_LEADER,
    AchievementCode.CRISIS_PROOF,
    AchievementCode.GOOD_PAYER,
)


def test_the_four_belong_to_the_expansion_with_icons_no_one_else_uses():
    company = [BY_CODE[code] for code in COMPANY_CODES]
    others = [a.icon for a in CATALOG if a.code not in COMPANY_CODES]

    assert {a.category for a in company} == {AchievementCategory.COMPANIES}
    assert not {a.icon for a in company} & set(others)
    assert len({a.icon for a in company}) == len(company)


@pytest.mark.parametrize(
    ("code", "facts", "below"),
    [
        (
            AchievementCode.FIRST_COMPANY,
            CompanyFacts(founded=True),
            NO_COMPANY_FACTS,
        ),
        (
            AchievementCode.MARKET_LEADER,
            CompanyFacts(founded=True, lead_streak=12),
            CompanyFacts(founded=True, lead_streak=11),
        ),
        (
            AchievementCode.CRISIS_PROOF,
            CompanyFacts(founded=True, profitable_recession_year=True),
            CompanyFacts(founded=True),
        ),
        (
            AchievementCode.GOOD_PAYER,
            CompanyFacts(founded=True, paid_debenture_at_maturity=True),
            CompanyFacts(founded=True),
        ),
    ],
)
def test_each_one_reaches_its_goal_in_the_exact_case_and_not_below(
    code: AchievementCode, facts: CompanyFacts, below: CompanyFacts
):
    achievement = BY_CODE[code]
    compute = METRICS[achievement.metric].compute

    assert compute(context(facts)) >= achievement.goal
    assert compute(context(below)) < achievement.goal
