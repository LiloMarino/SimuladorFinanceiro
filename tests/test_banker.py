"""A política do banqueiro bot: cada reação ao estado do banco."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from backend.core.enum import BankProduct, CreditGrade
from backend.features.banks.banker import BankerState, decide
from backend.features.banks.rules import (
    BACKING_LINE,
    BANKER,
    BANKER_STYLES,
    BOLD_BANKER,
    CAUTIOUS_BANKER,
    LINES,
    PRODUCTS,
)

# Um banco em equilíbrio: índice na folga, economia calma e público pedindo crédito
CALM = BankerState(
    basel=Decimal("0.15"),
    equity=Decimal(100_000),
    risk_assets=Decimal(600_000),
    spare_cash=Decimal(0),
    daily_deposits=Decimal(100_000),
    backing_room={product: Decimal(10_000) for product in BACKING_LINE},
    demand={(line, grade): Decimal(5_000) for line in LINES for grade in CreditGrade},
    public_offer={product: Decimal(50_000) for product in PRODUCTS},
    unemployment=Decimal("0.07"),
    unemployment_year_ago=Decimal("0.07"),
    rates={product: BANKER.rate_floor[product] for product in PRODUCTS},
    limit=None,
    owner_cash=Decimal(100_000),
    minimum_capital=Decimal(200_000),
    share_price=Decimal(100),
    closed_months=6,
    yearly_profit=Decimal(1_000),
    shares=Decimal(1_000),
    listed=False,
    months_since_sale=0,
    can_issue=False,
)


@pytest.mark.parametrize(
    ("unemployment", "year_ago", "grades"),
    [
        ("0.07", "0.07", BANKER.normal_grades),
        ("0.11", "0.11", BANKER.safe_grades),
        ("0.08", "0.07", BANKER.safe_grades),
    ],
    ids=["calmo", "desemprego alto", "desemprego subindo"],
)
def test_unemployment_picks_the_grades(unemployment, year_ago, grades):
    state = replace(
        CALM,
        unemployment=Decimal(unemployment),
        unemployment_year_ago=Decimal(year_ago),
    )

    assert decide(state).grades == grades


@pytest.mark.parametrize(
    ("changes", "payout"),
    [
        ({}, BANKER.payout),
        ({"basel": Decimal("0.14")}, Decimal(0)),
        ({"limit": "demand"}, Decimal(1)),
    ],
    ids=["mês comum", "índice abaixo da meta", "capital sobrando"],
)
def test_the_payout_follows_the_index(changes, payout):
    assert decide(replace(CALM, **changes)).payout == payout


def test_the_owner_contributes_when_the_index_falls_well_below_the_target():
    low = replace(CALM, basel=Decimal("0.11"), equity=Decimal(66_000))

    assert decide(CALM).contribution == 0
    assert decide(replace(low, basel=Decimal("0.13"))).contribution == 0
    # O que falta para a meta é 24.000; o teto do mês é um décimo do capital mínimo
    assert decide(low).contribution == 20_000
    assert decide(replace(low, owner_cash=Decimal(5_000))).contribution == 5_000
    assert decide(replace(low, owner_cash=Decimal(50))).contribution == 0


def test_the_short_capture_pays_more_up_to_the_ceiling():
    scarce = replace(CALM, public_offer={p: Decimal(100) for p in PRODUCTS})

    raised = decide(scarce).capture
    top = decide(replace(scarce, rates=dict(BANKER.rate_ceiling))).capture

    for product in PRODUCTS:
        assert raised[product].rate == CALM.rates[product] + BANKER.rate_step
        assert top[product].rate == BANKER.rate_ceiling[product]


def test_the_idle_cash_pays_less_and_captures_nothing():
    idle = replace(CALM, spare_cash=Decimal(500_000), rates=dict(BANKER.rate_ceiling))

    capture = decide(idle).capture

    for product in PRODUCTS:
        assert not capture[product].enabled
        assert capture[product].rate == BANKER.rate_ceiling[product] - BANKER.rate_step


def test_the_capture_uses_the_backed_securities_first_and_covers_the_need():
    capture = decide(CALM).capture
    wanted = sum(choice.monthly_volume for choice in capture.values())

    for product in BACKING_LINE:
        assert capture[product].monthly_volume == CALM.backing_room[product]
    assert capture[BankProduct.DAILY_CDB].monthly_volume > 0
    assert capture[BankProduct.TERM_CDB].monthly_volume > 0
    # O que se capta é o crédito que cabe na meta de Basileia
    assert wanted < CALM.equity / BANKER.target_basel


@pytest.mark.parametrize(
    ("closed_months", "profit", "listed", "offer"),
    [
        (11, "1000", False, 0),
        (12, "1000", False, 666),
        (12, "0", False, 0),
        (12, "-1000", False, 0),
        (12, "1000", True, 0),
    ],
    ids=["11 meses", "12 meses", "sem lucro", "prejuízo somado", "já na bolsa"],
)
def test_a_year_of_profit_opens_the_capital(closed_months, profit, listed, offer):
    state = replace(
        CALM,
        closed_months=closed_months,
        yearly_profit=Decimal(profit),
        listed=listed,
    )

    assert decide(state).offer == offer


@pytest.mark.parametrize(
    ("changes", "issuance"),
    [
        ({}, 250),
        ({"limit": "cash"}, 250),
        ({"limit": "demand"}, 0),
        ({"limit": None}, 0),
        ({"months_since_sale": 11}, 0),
        ({"can_issue": False}, 0),
        ({"listed": False}, 0),
    ],
    ids=[
        "falta capital",
        "falta caixa",
        "falta procura",
        "sem limite registrado",
        "já vendeu no ano",
        "algo em andamento",
        "fora da bolsa",
    ],
)
def test_the_listed_bank_issues_when_money_is_short_for_the_credit(changes, issuance):
    ready = replace(
        CALM, listed=True, limit="basel", months_since_sale=12, can_issue=True
    )

    assert decide(replace(ready, **changes)).issuance == issuance


def test_the_listed_bank_takes_no_contribution_from_the_owner():
    low = replace(CALM, basel=Decimal("0.11"), equity=Decimal(66_000))

    assert decide(replace(low, listed=True)).contribution == 0


@pytest.mark.parametrize(
    "style", BANKER_STYLES, ids=["equilibrado", "cauteloso", "ousado"]
)
def test_each_style_aims_at_its_own_basel(style):
    assert decide(CALM, style).target_basel == style.target_basel


def test_the_cautious_keeps_the_good_grades_and_the_bold_the_middle_ones():
    worse = replace(CALM, unemployment=Decimal("0.12"))

    assert decide(CALM, CAUTIOUS_BANKER).grades == BANKER.safe_grades
    assert decide(worse, BOLD_BANKER).grades == BANKER.normal_grades
