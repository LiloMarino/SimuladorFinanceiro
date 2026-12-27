"""As conquistas de opções e contratos futuros: o caso exato de cada uma, o que fica um
passo abaixo, e a mesma resposta depois de fechar e reabrir a partida."""

from __future__ import annotations

# A partida com derivativos vem do módulo dos testes de derivativos e entra como fixture
# ruff: noqa: F811
from datetime import date
from decimal import Decimal

import pytest

from backend.core.dto.events.derivative import DerivativeEventDTO
from backend.core.enum import (
    AchievementCode,
    DerivativeEventType,
    FutureContract,
    OptionKind,
)
from backend.features.achievements.catalog import BY_CODE
from backend.features.achievements.derivative_facts import (
    NO_FACTS,
    DerivativeFactsCache,
    future_streak,
    put_protected,
)
from backend.features.derivatives.book import DerivativeBook
from tests.test_derivatives import (  # noqa: F401
    BUY,
    PUT,
    SELL,
    STOCK,
    Match,
    match,
)
from tests.test_simulation_loader import started  # noqa: F401

CALL = OptionKind.CALL
TRADE = DerivativeEventType.OPTION_TRADE
EXPIRY = DerivativeEventType.OPTION_EXPIRY
ADJUSTMENT = DerivativeEventType.OPTION_ADJUSTMENT
FUTURE_TRADE = DerivativeEventType.FUTURE_TRADE
OPENED = date(2004, 1, 5)
EXPIRES = date(2004, 3, 19)


def option(
    event_type: DerivativeEventType,
    quantity: str,
    *,
    kind: OptionKind = PUT,
    strike: str = "40",
    day: date = OPENED,
    cost: str = "0",
    price: str = "0",
    result: str = "0",
    covered: str = "0",
) -> DerivativeEventDTO:
    return DerivativeEventDTO(
        simulation_id=1,
        player_id=1,
        event_date=day,
        event_type=event_type,
        ticker=STOCK,
        option_kind=kind,
        expiry=EXPIRES,
        strike=Decimal(strike),
        code=f"{STOCK}{strike}",
        quantity=Decimal(quantity),
        covered=Decimal(covered),
        cost=Decimal(cost),
        price=Decimal(price),
        result=Decimal(result),
    )


def future(
    quantity: str,
    *,
    cost: str,
    result: str = "0",
    expiry: date = EXPIRES,
    event_type: DerivativeEventType = FUTURE_TRADE,
) -> DerivativeEventDTO:
    return DerivativeEventDTO(
        simulation_id=1,
        player_id=1,
        event_date=OPENED,
        event_type=event_type,
        contract=FutureContract.INDEX,
        expiry=expiry,
        code="INDG",
        quantity=Decimal(quantity),
        cost=Decimal(cost),
        result=Decimal(result),
    )


def facts(events: list[DerivativeEventDTO]):
    cache = DerivativeFactsCache(
        lambda player_id: DerivativeBook(events),
        lambda ticker, day: Decimal(45),
        lambda player_id, ticker, day: Decimal(100),
    )
    return cache(1)


def protected(
    events: list[DerivativeEventDTO], close: str = "45", shares: str = "100"
) -> bool:
    return put_protected(
        events,
        lambda ticker, day: Decimal(close),
        lambda ticker, day: Decimal(shares),
    )


def bought_put(price: str, strike: str = "40") -> list[DerivativeEventDTO]:
    return [
        option(TRADE, "100", cost="200", strike=strike),
        option(EXPIRY, "-100", cost="-200", price=price, strike=strike, day=EXPIRES),
    ]


@pytest.mark.parametrize(
    ("price", "close", "shares", "expected"),
    [
        ("39.99", "45", "100", True),
        # A put que não paga
        ("40", "45", "100", False),
        # A ação não caiu do pregão em que a posição abriu
        ("39", "39", "100", False),
        ("38.99", "39", "100", True),
        # Sem ação da empresa na carteira
        ("30", "45", "0", False),
    ],
)
def test_the_air_bag_asks_for_shares_a_fall_and_a_paying_put(
    price: str, close: str, shares: str, expected: bool
):
    assert protected(bought_put(price), close, shares) is expected


@pytest.mark.parametrize(
    ("held_on", "expected"),
    [
        # As ações compradas depois da put, ainda na carteira no vencimento
        (EXPIRES, True),
        # As ações vendidas antes do vencimento
        (OPENED, False),
    ],
)
def test_the_air_bag_asks_for_the_shares_on_the_expiry(held_on: date, expected: bool):
    assert (
        put_protected(
            bought_put("30"),
            lambda ticker, day: Decimal(45),
            lambda ticker, day: Decimal(100 if day == held_on else 0),
        )
        is expected
    )


def test_the_written_put_is_no_air_bag():
    events = [
        option(TRADE, "-100", cost="-200"),
        option(EXPIRY, "100", cost="200", price="30", day=EXPIRES),
    ]

    assert not protected(events)


@pytest.mark.parametrize(
    ("strike", "quantity", "price", "expected"),
    [
        # Desdobramento de 1 para 2: o fechamento de 38 vale 19 depois dele
        ("20", "200", "18.99", True),
        ("20", "200", "19", False),
        # Dividendo de R$ 2 por ação: o fechamento de 38 vale 36
        ("38", "100", "35.99", True),
        ("38", "100", "36", False),
    ],
)
def test_the_fall_of_the_air_bag_follows_the_company_event(
    strike: str, quantity: str, price: str, expected: bool
):
    events = [
        option(TRADE, "100", cost="200"),
        option(ADJUSTMENT, "-100", cost="-200"),
        option(ADJUSTMENT, quantity, cost="200", strike=strike),
        option(
            EXPIRY,
            f"-{quantity}",
            cost="-200",
            price=price,
            strike=strike,
            day=EXPIRES,
        ),
    ]

    assert protected(events, close="38") is expected


@pytest.mark.parametrize(("result", "expected"), [("900", True), ("899.99", False)])
def test_the_winning_ticket_receives_ten_times_the_cost(result: str, expected: bool):
    events = [
        option(TRADE, "300", cost="100", kind=CALL),
        option(TRADE, "-300", cost="-100", result=result, kind=CALL),
    ]

    assert facts(events).winning_ticket is expected


@pytest.mark.parametrize(
    ("kind", "price", "expected"),
    [
        (CALL, "40", True),
        (CALL, "40.01", False),
        (PUT, "40", True),
        (PUT, "39.99", False),
    ],
)
def test_the_bought_option_that_expires_worth_nothing_turns_to_dust(
    kind: OptionKind, price: str, expected: bool
):
    events = [
        option(TRADE, "100", cost="200", kind=kind),
        option(EXPIRY, "-100", cost="-200", price=price, kind=kind, day=EXPIRES),
    ]

    assert facts(events).worthless_option is expected


def covered_call(strike: str, price: str, covered: str = "500"):
    return [
        option(TRADE, "-500", cost="-900", kind=CALL, strike=strike, covered=covered),
        option(
            EXPIRY,
            "500",
            cost="900",
            price=price,
            kind=CALL,
            strike=strike,
            covered=f"-{covered}",
            day=EXPIRES,
        ),
    ]


def test_each_expired_covered_series_drips_once():
    one = covered_call("40", "40")

    assert facts(one).covered_calls_expired == 1
    # Exercida, e descoberta
    assert facts(covered_call("40", "40.01")).covered_calls_expired == 0
    assert facts(covered_call("40", "39", covered="0")).covered_calls_expired == 0

    goal = BY_CODE[AchievementCode.DRIP_DRIP].goal
    series = [e for n in range(12) for e in covered_call(str(40 + n), "30")]
    assert facts(series[:-2]).covered_calls_expired == goal - 1
    assert facts(series).covered_calls_expired == goal


def operation(result: str, expiry: date = EXPIRES) -> list[DerivativeEventDTO]:
    # Um contrato de índice a 120.000 pontos vale R$ 24.000
    return [
        future("1", cost="120000", expiry=expiry),
        future("-1", cost="-120000", result=result, expiry=expiry),
    ]


def test_the_streak_asks_two_percent_of_the_contract():
    assert future_streak(operation("480")) == 1
    assert future_streak(operation("479.99")) == 0
    assert future_streak(operation("480") * 2 + operation("479.99")) == 2
    broken = operation("480") * 9 + operation("-1") + operation("480") * 9
    assert future_streak(broken) == 9
    goal = BY_CODE[AchievementCode.LAPLACE_DEMON].goal
    assert future_streak(operation("480") * 10) == goal


@pytest.mark.parametrize(("last", "expected"), [("48", 1), ("47.99", 0)])
def test_the_position_closed_in_parts_is_one_operation(last: str, expected: int):
    events = [
        future("10", cost="1200000"),
        *(future("-1", cost="-120000", result="480") for _ in range(9)),
        future("-1", cost="-120000", result=str(Decimal(last) * 10)),
    ]

    assert future_streak(events) == expected


def test_moving_the_contract_to_another_account_closes_nothing():
    transfer = DerivativeEventType.TRANSFER
    events = [
        *operation("480"),
        future("2", cost="240000"),
        future("-1", cost="-120000", result="1"),
        future("-1", cost="-120000", event_type=transfer),
    ]

    assert future_streak(events) == 1


@pytest.mark.parametrize(
    "event_type",
    [
        DerivativeEventType.FUTURE_EXPIRY,
        DerivativeEventType.FUTURE_FORCED_CLOSE,
    ],
)
def test_the_expiry_and_the_margin_cut_close_the_operation(
    event_type: DerivativeEventType,
):
    events = [
        future("1", cost="120000"),
        future("-1", cost="-120000", result="480", event_type=event_type),
    ]

    assert future_streak(events) == 1


def test_the_account_without_closings_reads_nothing():
    def unused(*_args):
        raise AssertionError("sem encerramento, nada é lido")

    cache = DerivativeFactsCache(
        lambda player_id: DerivativeBook([option(TRADE, "100", cost="200")]),
        unused,
        unused,
    )

    assert cache(1) is NO_FACTS


def test_the_match_reaches_the_same_facts_after_closing_and_reopening(
    match: Match, monkeypatch: pytest.MonkeyPatch
):
    match.shares(BUY)
    match.option(BUY, kind=PUT)
    match.option(SELL, kind=CALL, strike="44")
    monkeypatch.setattr(match.desk.market, "delisted", lambda ticker: False)
    while match.sim._current_date < date(2004, 3, 18):
        match.sim.next_tick()
    match.prices[STOCK] = Decimal("0.50")
    match.sim.next_tick()

    before = match.sim._achievements._sources.derivative_facts(match.ana.id)
    assert before.put_protected
    assert before.covered_calls_expired == 1
    assert not before.worthless_option

    resumed = match.reload()

    after = resumed._achievements._sources.derivative_facts(match.ana.id)
    assert after == before
