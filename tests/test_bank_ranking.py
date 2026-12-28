"""O ranking de crédito com os bancões, o teste de estresse e as conquistas do Banco."""

from __future__ import annotations

# A partida com banco vem do módulo dos testes de banco e entra como fixture
# ruff: noqa: F811
from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from backend.core import repository
from backend.core.dto.bank import BankCellDTO, BankMonthDTO, BankSummaryDTO
from backend.core.enum import (
    AchievementCode,
    BankCreditLine,
    CreditGrade,
)
from backend.core.runtime.event_manager import EventManager
from backend.core.runtime.simulation_manager import SimulationManager
from backend.features.banks.ranking import credit_ranking, tops_ranking
from backend.features.banks.rules import BIG_BANK_CREDIT
from backend.features.banks.stress import ended_recessions, withstood
from backend.features.economy.growth import MacroCourse, MacroMonth
from backend.features.simulation.simulation import Simulation
from backend.features.simulation.simulation_loader import SimulationLoader
from tests.test_bank_book import book, found, match  # noqa: F401
from tests.test_simulation_loader import started  # noqa: F401

# Com o mercado em 77.283,80, a Caixa fica com 14.123,20 quando um banco empresta o mesmo
BASE = Decimal("7728.38")
CAIXA = Decimal("14123.20")
CENT = Decimal("0.01")


def bank(number: int, credit: Decimal) -> BankSummaryDTO:
    return BankSummaryDTO(
        id=number,
        ticker=f"BNC{number}3",
        name=f"Banco {number}",
        owner_player_id=number,
        owner=f"Dono {number}",
        basel=None,
        credit=credit,
        capture={},
        credit_adjustment=Decimal(0),
        equity=Decimal(0),
        quotas=Decimal(0),
        nav=None,
        price=None,
        my_quotas=Decimal(0),
        viewer_share=Decimal(0),
        listed_on=None,
        offer_quotas=None,
        offer_remaining=None,
        offer_price=None,
        offer_ends_on=None,
    )


@pytest.mark.parametrize("credits", [[], ["1000"], ["333.33", "333.33", "333.34"]])
@pytest.mark.parametrize("base", ["0", "30000", "33333.33"])
def test_the_shares_always_add_up_to_everything(base: str, credits: list[str]):
    banks = [bank(n, Decimal(value)) for n, value in enumerate(credits, 1)]

    ranking = credit_ranking(Decimal(base), banks)

    assert sum(row.share for row in ranking) == 1
    assert len(ranking) == len(BIG_BANK_CREDIT) + len(banks)
    market = max(Decimal(base) * 10, sum((b.credit for b in banks), Decimal(0)))
    # O corte nos centavos deixa menos de um centavo por bancão fora da soma
    missing = market - sum(row.credit for row in ranking)
    assert 0 <= missing < CENT * len(BIG_BANK_CREDIT)


def test_the_big_banks_split_the_rest_by_their_real_credit():
    ranking = credit_ranking(Decimal(30000), [])

    assert [row.name for row in ranking] == [b.value for b in BIG_BANK_CREDIT]
    assert [row.position for row in ranking] == list(range(1, 15))
    assert ranking[0].credit == Decimal("67082.32")
    assert ranking[0].share == Decimal("0.224")
    assert ranking[0].bank_id is None
    # Sem ninguém ter aportado não há mercado, e a proporção é a mesma
    empty = credit_ranking(Decimal(0), [])
    assert [row.share for row in empty] == [row.share for row in ranking]
    assert {row.credit for row in empty} == {0}


@pytest.mark.parametrize(
    ("credit", "position", "tops"),
    [
        (CAIXA + CENT, 1, True),
        (CAIXA, 1, False),
        (CAIXA - CENT, 2, False),
    ],
)
def test_the_first_place_asks_more_than_the_biggest_big_bank(
    credit: Decimal, position: int, tops: bool
):
    ranking = credit_ranking(BASE, [bank(1, credit)])

    mine = next(row for row in ranking if row.bank_id == 1)
    assert mine.position == position
    assert tops_ranking(BASE, {1: credit}, 1) is tops
    assert not tops_ranking(BASE, {1: credit}, 2)


def test_tied_banks_share_the_position():
    tied = Decimal(30000)
    banks = [bank(1, tied), bank(2, tied)]

    ranking = credit_ranking(BASE, banks)

    assert [(row.bank_id, row.position) for row in ranking[:2]] == [(1, 1), (2, 1)]
    assert ranking[2].position == 3
    credits = {1: tied, 2: tied}
    assert tops_ranking(BASE, credits, 1)
    assert tops_ranking(BASE, credits, 2)
    assert not tops_ranking(BASE, {1: tied, 2: tied + CENT}, 1)


def test_the_room_that_lends_more_than_the_market_leaves_nothing_to_big_banks():
    ranking = credit_ranking(BASE, [bank(1, Decimal(100000))])

    assert ranking[0].bank_id == 1
    assert ranking[0].share == 1
    assert {row.credit for row in ranking[1:]} == {0}


def quarter(*growths: str) -> list[MacroMonth]:
    """Meses seguidos de 2004 a partir de março, com o PIB de 12 meses de cada um."""
    return [
        cast(
            MacroMonth,
            SimpleNamespace(month_end=date(2004, month, 28), growth=Decimal(growth)),
        )
        for month, growth in enumerate(growths, 3)
    ]


@pytest.mark.parametrize(
    ("growths", "ended"),
    [
        (("-0.01", "-0.01", "0"), 0),
        (("-0.01", "-0.01", "-0.01", "0"), 1),
        # A recessão que ainda corre não conta
        (("-0.01", "-0.01", "-0.01"), 0),
        (("-1", "-1", "-1", "1", "-1", "-1", "-1", "1"), 2),
    ],
)
def test_a_recession_is_three_months_or_more_that_already_ended(
    growths: tuple[str, ...], ended: int
):
    assert len(ended_recessions(quarter(*growths))) == ended


def closing(month: date, basel: str | None = "0.105", credit: str = "1000"):
    zero = Decimal(0)
    return BankMonthDTO(
        month=month,
        closed_on=month,
        tax=zero,
        profit=zero,
        payout=zero,
        credit=Decimal(credit),
        deposits=zero,
        securities=zero,
        equity=zero,
        cash=zero,
        basel=None if basel is None else Decimal(basel),
    )


RECESSION = [date(2004, 4, 1), date(2004, 5, 1), date(2004, 6, 1)]
BEFORE = date(2004, 3, 1)


def test_the_bank_withstands_with_the_minimum_basel_in_every_month():
    months = {month: closing(month) for month in RECESSION}

    assert withstood(RECESSION, BEFORE, months)
    # Fundado, ou trocando de dono, já dentro da recessão
    assert not withstood(RECESSION, date(2004, 4, 2), months)
    for spoiled in (
        closing(RECESSION[1], basel="0.104999"),
        closing(RECESSION[1], basel=None),
        closing(RECESSION[1], credit="0"),
    ):
        assert not withstood(RECESSION, BEFORE, months | {RECESSION[1]: spoiled})
    del months[RECESSION[2]]
    assert not withstood(RECESSION, BEFORE, months)


def unlocked(sim: Simulation, user_id: int) -> set[AchievementCode]:
    EventManager.flush()
    return repository.achievements.unlocked_codes(user_id)


def lend(sim: Simulation, ticker: str, credit: Decimal) -> None:
    venture = book(sim).market.ventures[ticker]
    cell = BankCellDTO(
        line=BankCreditLine.MORTGAGE, grade=CreditGrade.AAA, current=credit
    )
    state = venture.terms.state.model_copy(update={"cells": [cell]})
    book(sim)._set_state(venture, state)


def test_the_bank_above_the_big_ones_is_first_and_earns_it_at_the_turn(match):
    sim, ana = match
    assert ana.user_id is not None
    found(sim, ana)
    sim.next_tick()
    lend(sim, "AURA3", Decimal(10_000_000))

    first = sim.get_banks(ana).ranking[0]

    assert (first.name, first.owner_player_id, first.position) == ("Aura", ana.id, 1)
    assert first.credit >= Decimal(1_000_000)
    assert first.share == 1
    assert AchievementCode.TOO_BIG_TO_BREAK not in unlocked(sim, ana.user_id)

    while sim._current_date < date(2004, 4, 1):
        sim.next_tick()

    assert {
        AchievementCode.FIRST_TIME_BANKER,
        AchievementCode.TOO_BIG_TO_BREAK,
    } <= unlocked(sim, ana.user_id)


def test_the_stress_test_comes_when_the_recession_ends_even_after_reopening(
    match, monkeypatch: pytest.MonkeyPatch
):
    sim, ana = match
    assert ana.user_id is not None
    # Recessão de abril a junho, e julho já sem PIB negativo
    start = sim._macro._initial
    months = [
        replace(start, month_end=date(2004, month, day), growth=Decimal(growth))
        for month, day, growth in [
            (3, 31, "0.02"),
            (4, 30, "-0.01"),
            (5, 31, "-0.02"),
            (6, 30, "-0.01"),
            (7, 31, "0.01"),
        ]
    ]
    monkeypatch.setattr(
        MacroCourse,
        "months_until",
        lambda self, day: [month for month in months if month.month_end <= day],
    )
    found(sim, ana)
    sim.next_tick()
    lend(sim, "AURA3", Decimal(1000))
    while sim._current_date < date(2004, 5, 17):
        sim.next_tick()

    EventManager.flush()
    summary = repository.simulation.get_simulation(sim.settings.id)
    assert summary is not None
    SimulationManager.clear_simulation()
    SimulationLoader.load(summary)
    resumed = SimulationManager.get_active_simulation()

    while resumed._current_date < date(2004, 7, 30):
        resumed.next_tick()
    assert AchievementCode.STRESS_TEST not in unlocked(resumed, ana.user_id)

    while resumed._current_date < date(2004, 8, 2):
        resumed.next_tick()
    assert AchievementCode.STRESS_TEST in unlocked(resumed, ana.user_id)
