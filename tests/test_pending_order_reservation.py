"""O que as ordens pendentes seguram na posição e no caixa depois que o jogador sai e entra de novo."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest

from backend.core import repository
from backend.core.dto.events.base_event import BaseEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.enum import EquityEventType, OrderAction
from backend.core.exceptions import InsufficentPositionError
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.core.runtime.event_manager import EventManager
from backend.features.simulation.simulation import Simulation
from backend.features.variable_income import matching_engine as me
from backend.features.variable_income.entities.order import (
    MARKET_CLIENT_ID,
    LimitOrder,
    StopOrder,
)
from backend.features.variable_income.matching_engine import MatchingEngine
from tests.test_leverage import PLAYER, TICKER, LeverageEngine

DAY = date(2024, 3, 4)
SELL = OrderAction.SELL
BUY = OrderAction.BUY


@pytest.fixture
def held(
    monkeypatch: pytest.MonkeyPatch, captured_events: list[BaseEventDTO]
) -> tuple[LeverageEngine, MatchingEngine]:
    """100 ações a R$ 40 compradas (evento no banco), R$ 10.000 em caixa e o livro ligado à corretora."""
    bought = EquityEventDTO(
        simulation_id=1,
        player_id=1,
        ticker=TICKER,
        event_type=EquityEventType.BUY,
        quantity=Decimal(100),
        price=Decimal(40),
        event_date=DAY,
        impact_factor=Decimal(1),
    )
    monkeypatch.setattr(repository.portfolio, "get_equity_events", lambda *_: [bought])
    monkeypatch.setattr(me, "notify", lambda **_: None)
    monkeypatch.setattr(EventManager, "flush", lambda: None)

    engine = LeverageEngine("10000")
    return engine, MatchingEngine(engine.broker)


def _sell(size: int, **kwargs) -> LimitOrder:
    return LimitOrder(
        placed_on=DAY,
        client_id=PLAYER,
        ticker=TICKER,
        price=50.0,
        size=Decimal(size),
        action=SELL,
        **kwargs,
    )


def _buy(size: int) -> LimitOrder:
    return LimitOrder(
        placed_on=DAY,
        client_id=PLAYER,
        ticker=TICKER,
        price=30.0,
        size=Decimal(size),
        action=BUY,
    )


def _stop_sell(size: int) -> StopOrder:
    return StopOrder(
        placed_on=DAY,
        client_id=PLAYER,
        ticker=TICKER,
        trigger_price=35.0,
        size=Decimal(size),
        action=SELL,
    )


def _leave_and_return(engine: LeverageEngine) -> None:
    """A saída do jogador roda o `clear_user_cache` da partida; a posição volta dos eventos."""
    simulation = SimpleNamespace(
        _engine=SimpleNamespace(
            _cash={},
            _contributed={},
            broker=engine.broker,
            fixed_broker=SimpleNamespace(_assets={}),
            credit_book=SimpleNamespace(forget=lambda _client: None),
            derivatives=SimpleNamespace(forget=lambda _client: None),
        )
    )
    clear = cast(Any, Simulation.clear_user_cache).__wrapped__
    clear(simulation, PLAYER)


def _position(engine: LeverageEngine):
    return engine.broker.get_positions(PLAYER)[TICKER]


def _dto(engine: LeverageEngine):
    return engine.position_dto(PLAYER, _position(engine))


def test_before_leaving_the_order_holds_all_the_shares(held):
    engine, matching = held
    matching.submit(_sell(100))

    position = _position(engine)

    assert (position.size, position.reserved, position.free) == (100, 100, 0)
    assert _dto(engine).reserved == 100
    with pytest.raises(UnprocessableEntityError, match="reservadas"):
        engine.broker.set_lending(PLAYER, TICKER, True)
    with pytest.raises(InsufficentPositionError):
        engine.broker.reserve_limit_order(_sell(100))


def test_the_order_still_rests_in_the_book_after_leaving(held):
    engine, matching = held
    matching.submit(_sell(100))

    _leave_and_return(engine)

    assert [o.size for o in matching.order_book.orders_of(PLAYER)] == [100]


def test_the_reservation_comes_back_with_the_position_after_leaving(held):
    engine, matching = held
    matching.submit(_sell(100))

    _leave_and_return(engine)
    position = _position(engine)

    # A posição é refeita dos eventos de compra e venda: a reserva da ordem não é evento
    assert (position.size, position.reserved, position.free) == (100, 100, 0)
    assert _dto(engine).reserved == 100


def test_the_shares_of_a_pending_sell_cannot_be_lent_after_leaving(held):
    engine, matching = held
    matching.submit(_sell(100))

    _leave_and_return(engine)

    with pytest.raises(UnprocessableEntityError, match="reservadas"):
        engine.broker.set_lending(PLAYER, TICKER, True)


def test_a_second_sell_of_the_same_shares_is_refused_after_leaving(held):
    engine, matching = held
    matching.submit(_sell(100))

    _leave_and_return(engine)

    with pytest.raises(InsufficentPositionError):
        matching.submit(_sell(100))


def test_a_pending_stop_sell_keeps_its_reservation_after_leaving(held):
    engine, matching = held
    stop = _stop_sell(60)
    engine.broker.reserve_limit_order(stop)
    matching.order_book.add_stop(stop)

    _leave_and_return(engine)
    position = _position(engine)

    assert (position.reserved, position.free) == (60, 40)
    with pytest.raises(InsufficentPositionError):
        matching.submit(_sell(50))


def test_a_partly_executed_sell_reserves_only_what_is_left(
    held, monkeypatch: pytest.MonkeyPatch
):
    engine, matching = held
    order = _sell(100)
    matching.submit(order)
    matching._execute_trade(
        _limit_from_market(BUY, 60), order, price=50.0, qty=Decimal(60)
    )
    # A execução grava o evento de venda, e é dele que a posição volta
    events = repository.portfolio.get_equity_events(1, 1)
    sold = events[0].model_copy(
        update={"event_type": EquityEventType.SELL, "quantity": Decimal(60)}
    )
    monkeypatch.setattr(
        repository.portfolio, "get_equity_events", lambda *_: [*events, sold]
    )

    _leave_and_return(engine)
    position = _position(engine)

    assert order.remaining == 40
    assert (position.size, position.reserved, position.free) == (40, 40, 0)


def test_a_trade_on_a_pending_sell_after_leaving_releases_what_it_sold(held):
    engine, matching = held
    order = _sell(100)
    matching.submit(order)

    _leave_and_return(engine)
    matching._execute_trade(
        _limit_from_market(BUY, 60), order, price=50.0, qty=Decimal(60)
    )
    position = _position(engine)

    assert (position.size, position.reserved, position.free) == (40, 40, 0)


def test_a_pending_leveraged_sell_keeps_the_shares_it_holds_after_leaving(held):
    engine, matching = held
    order = _sell(150, leveraged=True)
    matching.submit(order)
    assert order.held_shares == 100
    cash_before = engine.get_cash(PLAYER)

    _leave_and_return(engine)
    position = _position(engine)

    assert (position.size, position.reserved, position.free) == (100, 100, 0)
    assert order.held_shares == 100
    assert engine.get_cash(PLAYER) == cash_before


def test_a_trade_on_a_pending_leveraged_sell_after_leaving_releases_what_it_sold(held):
    engine, matching = held
    order = _sell(150, leveraged=True)
    matching.submit(order)

    _leave_and_return(engine)
    matching._execute_trade(
        _limit_from_market(BUY, 60), order, price=50.0, qty=Decimal(60)
    )
    position = _position(engine)

    assert order.held_shares == 40
    assert (position.size, position.reserved) == (40, 40)


def test_a_pending_buy_keeps_the_reserved_cash_once_after_leaving(held):
    engine, matching = held
    order = _buy(100)
    matching.submit(order)
    cash_after_reserve = engine.get_cash(PLAYER)
    assert cash_after_reserve == Decimal(10000) - 30 * 100

    _leave_and_return(engine)

    # O caixa é o gravado: a reserva da compra é lançamento e não se refaz
    assert engine.get_cash(PLAYER) == cash_after_reserve
    assert _position(engine).reserved == 0
    assert order.reserved_cash == 30 * 100


def _limit_from_market(action: OrderAction, size: int) -> LimitOrder:
    """A contraparte do mercado que cruza a ordem do jogador."""
    return LimitOrder(
        placed_on=DAY,
        client_id=MARKET_CLIENT_ID,
        ticker=TICKER,
        price=50.0,
        size=Decimal(size),
        action=action,
    )
