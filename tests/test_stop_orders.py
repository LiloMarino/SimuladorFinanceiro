# ruff: noqa: F811
# A fixture `history` vem do test_broker: o mesmo histórico de posições
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

import backend.features.variable_income.matching_engine as me
from backend.core.enum import (
    EquityEventType,
    OrderAction,
    OrderStatus,
    OrderType,
    OrderValidity,
    TriggerDirection,
)
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.features.variable_income.entities.candle import Candle
from backend.features.variable_income.entities.order import (
    MARKET_CLIENT_ID,
    LimitOrder,
    StopOrder,
)
from backend.features.variable_income.matching_engine import (
    MatchingEngine,
    touches_trigger,
    trigger_direction,
)
from tests.fakes import FakeSimulationEngine
from tests.test_broker import BUYER, SELLER, _broker, history  # noqa: F401

SENT_DAY = date(2020, 1, 2)
NEXT_DAY = date(2020, 1, 3)


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """Avisos que o motor mandou, com a liquidez sintética calada: o book é o que o teste põe nele."""
    events: list[dict[str, Any]] = []
    monkeypatch.setattr(me, "notify", lambda **kwargs: events.append(kwargs))
    monkeypatch.setattr(me.MarketLiquidity, "refresh", lambda *_args, **_kwargs: None)
    return events


def _candle(day: date, *, low: float, high: float, close: float | None = None):
    return Candle(
        ticker="ABCD",
        price_date=day,
        open=low,
        high=high,
        low=low,
        close=close if close is not None else high,
        volume=1000,
    )


def _engine(**cash: str) -> tuple[MatchingEngine, FakeSimulationEngine]:
    """Motor com o último fechamento de R$ 20,00 no dia do envio."""
    broker, engine = _broker(**cash)
    matching = MatchingEngine(broker)
    matching.market_data.add_candle(_candle(SENT_DAY, low=20, high=20, close=20))
    return matching, engine


def _stop(
    client_id,
    action: OrderAction,
    trigger: float,
    size: int = 10,
    *,
    limit: float | None = None,
    validity: OrderValidity = OrderValidity.UNTIL_CANCELED,
) -> StopOrder:
    return StopOrder(
        placed_on=SENT_DAY,
        client_id=client_id,
        ticker="ABCD",
        size=Decimal(size),
        action=action,
        trigger_price=trigger,
        price=limit,
        validity=validity,
    )


def _resting(
    matching: MatchingEngine,
    client_id,
    action: OrderAction,
    price: float,
    size: int,
) -> None:
    matching.order_book.add(
        LimitOrder(
            placed_on=SENT_DAY,
            client_id=client_id,
            ticker="ABCD",
            price=price,
            size=Decimal(size),
            action=action,
        )
    )


def _tick(matching: MatchingEngine, candle: Candle) -> None:
    matching.market_data.add_candle(candle)
    matching.on_tick("ABCD")


def _own_shares(history) -> None:
    history({"seller": [(EquityEventType.BUY, "8", 10)]})


def test_trigger_direction_follows_the_current_price():
    assert trigger_direction(18, 20) is TriggerDirection.FALL
    assert trigger_direction(25, 20) is TriggerDirection.RISE
    with pytest.raises(UnprocessableEntityError, match="acima ou abaixo"):
        trigger_direction(20, 20)


def test_stop_sell_fires_on_the_low_of_the_candle(history, sent):
    """Venda stop loss: a mínima da vela toca o gatilho abaixo do preço e a venda executa."""
    _own_shares(history)
    matching, engine = _engine()
    _resting(matching, MARKET_CLIENT_ID, OrderAction.BUY, 17, 10)
    stop = _stop(SELLER, OrderAction.SELL, 18)
    matching.submit(stop)
    assert stop.direction is TriggerDirection.FALL
    assert matching.broker.get_available_position(SELLER, "ABCD") == 0

    _tick(matching, _candle(NEXT_DAY, low=17.5, high=19.5, close=18.5))

    assert matching.order_book.find(stop.id) is None
    assert engine.cash[SELLER] == Decimal("170")
    assert matching.broker.get_positions(SELLER).get("ABCD") is None


def test_stop_fires_on_the_high_of_the_candle(history, sent):
    """Compra stop e venda stop gain: a máxima da vela toca o gatilho acima do preço."""
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    _resting(matching, MARKET_CLIENT_ID, OrderAction.SELL, 21.5, 10)
    _resting(matching, MARKET_CLIENT_ID, OrderAction.BUY, 26, 10)
    buy = _stop(BUYER, OrderAction.BUY, 22)
    gain = _stop(SELLER, OrderAction.SELL, 25)
    matching.submit(buy)
    matching.submit(gain)
    assert (buy.direction, gain.direction) == (
        TriggerDirection.RISE,
        TriggerDirection.RISE,
    )

    _tick(matching, _candle(NEXT_DAY, low=21, high=26, close=25))

    assert matching.order_book.find(buy.id) is None
    assert matching.order_book.find(gain.id) is None
    assert engine.cash[BUYER] == Decimal("785")
    assert engine.cash[SELLER] == Decimal("260")


def test_stop_stays_armed_without_touching_the_trigger(history, sent):
    """A vela que não chega ao gatilho deixa a ordem armada e o bloqueio de pé."""
    _own_shares(history)
    matching, _ = _engine()
    stop = _stop(SELLER, OrderAction.SELL, 18)
    matching.submit(stop)

    _tick(matching, _candle(NEXT_DAY, low=19, high=21, close=20))

    assert matching.order_book.find(stop.id) is stop
    assert stop.status is OrderStatus.PENDING
    assert matching.broker.get_available_position(SELLER, "ABCD") == 0


def test_stop_is_checked_from_the_next_session(history, sent):
    """A vela do dia do envio não dispara a ordem."""
    _own_shares(history)
    matching, _ = _engine()
    stop = _stop(SELLER, OrderAction.SELL, 18)
    matching.submit(stop)

    _tick(matching, _candle(SENT_DAY, low=15, high=20, close=19))

    assert matching.order_book.find(stop.id) is stop


def test_stop_buy_with_a_gap_buys_less_and_returns_the_rest(history, sent):
    """O gatilho vezes a quantidade é o teto: com salto de preço compra menos e o resto volta ao caixa."""
    matching, engine = _engine(buyer="1000")
    _resting(matching, MARKET_CLIENT_ID, OrderAction.SELL, 23, 20)
    stop = _stop(BUYER, OrderAction.BUY, 22)
    matching.submit(stop)
    assert engine.cash[BUYER] == Decimal("780")

    _tick(matching, _candle(NEXT_DAY, low=21, high=24, close=23))

    # 220 pagam 9 unidades a R$ 23,00 (207); o resto do bloqueio volta
    assert matching.broker.get_positions(BUYER)["ABCD"].size == 9
    assert engine.cash[BUYER] == Decimal("793")
    assert matching.order_book.find(stop.id) is None


def test_stop_limit_becomes_a_resting_limit_order(history, sent):
    """Stop limitado vira ordem limitada ao preço do jogador, que fica no livro com o bloqueio."""
    matching, engine = _engine(buyer="1000")
    _resting(matching, MARKET_CLIENT_ID, OrderAction.SELL, 23, 5)
    stop = _stop(BUYER, OrderAction.BUY, 22, limit=22.5)
    matching.submit(stop)
    assert stop.order_type is OrderType.STOP_LIMIT
    assert engine.cash[BUYER] == Decimal("775")

    _tick(matching, _candle(NEXT_DAY, low=21, high=23, close=22.8))

    resting = matching.order_book.find(stop.id)
    assert isinstance(resting, LimitOrder)
    assert resting.price == 22.5
    assert resting.status is OrderStatus.PENDING
    assert resting.to_dto().order_type is OrderType.LIMIT
    assert engine.cash[BUYER] == Decimal("775")


@pytest.mark.parametrize("kind", ["limit", "stop"])
def test_day_order_expires_after_the_next_session(history, sent, kind):
    """Vale hoje: o que não executou nem disparou no próximo pregão é cancelado e o bloqueio volta."""
    matching, engine = _engine(buyer="1000")
    if kind == "limit":
        order: LimitOrder | StopOrder = LimitOrder(
            placed_on=SENT_DAY,
            client_id=BUYER,
            ticker="ABCD",
            price=15,
            size=Decimal(10),
            action=OrderAction.BUY,
            validity=OrderValidity.DAY,
        )
    else:
        order = _stop(BUYER, OrderAction.BUY, 22, validity=OrderValidity.DAY)
    matching.submit(order)
    assert engine.cash[BUYER] < Decimal("1000")

    _tick(matching, _candle(NEXT_DAY, low=19, high=21, close=20))

    assert order.status is OrderStatus.CANCELED
    assert matching.order_book.find(order.id) is None
    assert engine.cash[BUYER] == Decimal("1000")
    assert any(event["event"] == "order_canceled" for event in sent)


def test_day_stop_limit_that_fires_without_executing_is_canceled(history, sent):
    """O stop limitado que dispara, não executa e vale hoje é cancelado no mesmo pregão."""
    matching, engine = _engine(buyer="1000")
    stop = _stop(BUYER, OrderAction.BUY, 22, limit=22.5, validity=OrderValidity.DAY)
    matching.submit(stop)

    _tick(matching, _candle(NEXT_DAY, low=21, high=23, close=22.8))

    assert matching.order_book.find(stop.id) is None
    assert engine.cash[BUYER] == Decimal("1000")


def test_cancel_all_and_cancel_ticker_include_the_stop(history, sent):
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    sell = _stop(SELLER, OrderAction.SELL, 18)
    buy = _stop(BUYER, OrderAction.BUY, 22)
    matching.submit(sell)
    matching.submit(buy)
    assert matching.order_book.orders_of(BUYER) == [buy]

    assert matching.cancel_ticker("ABCD") == 2

    assert engine.cash[BUYER] == Decimal("1000")
    assert matching.broker.get_available_position(SELLER, "ABCD") == 10

    again = _stop(BUYER, OrderAction.BUY, 22)
    matching.submit(again)
    assert matching.cancel_all() == 1
    assert engine.cash[BUYER] == Decimal("1000")
    assert matching.order_book.all_open() == []


def test_cancel_all_of_the_released_game_frees_the_stop_reservation(history, sent):
    """Liberar a partida cancela a stop aberta e devolve ações e caixa."""
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    matching.submit(_stop(SELLER, OrderAction.SELL, 18))
    matching.submit(_stop(BUYER, OrderAction.BUY, 22, limit=22.5))

    assert matching.cancel_all() == 2

    assert engine.cash[BUYER] == Decimal("1000")
    assert matching.broker.get_available_position(SELLER, "ABCD") == 10


def test_trigger_equal_to_the_price_is_refused_without_reserving(history, sent):
    matching, engine = _engine(buyer="1000")
    stop = _stop(BUYER, OrderAction.BUY, 20)

    with pytest.raises(UnprocessableEntityError, match="R\\$ 20,00"):
        matching.submit(stop)

    assert engine.cash[BUYER] == Decimal("1000")
    assert matching.order_book.find(stop.id) is None


def test_stop_fired_by_a_candle_without_volume_is_canceled_with_the_reason(
    history, sent
):
    """Sem oferta no livro, a stop disparada cancela, devolve a reserva e conta o motivo."""
    matching, engine = _engine(buyer="1000")
    stop = _stop(BUYER, OrderAction.BUY, 22)
    matching.submit(stop)

    _tick(matching, _candle(NEXT_DAY, low=21, high=23, close=22.8))

    canceled = [event for event in sent if event["event"] == "order_canceled"]
    assert len(canceled) == 1
    assert "não havia oferta de venda" in canceled[0]["payload"]["reason"]
    assert canceled[0]["to"] == BUYER
    assert stop.status is OrderStatus.PENDING
    assert matching.order_book.find(stop.id) is None
    assert engine.cash[BUYER] == Decimal("1000")


def test_stop_fired_by_a_gap_above_the_ceiling_is_canceled_with_the_reason(
    history, sent
):
    """O teto (gatilho x quantidade) não paga nem uma unidade: cancela e devolve o caixa."""
    matching, engine = _engine(buyer="1000")
    _resting(matching, MARKET_CLIENT_ID, OrderAction.SELL, 30, 20)
    stop = _stop(BUYER, OrderAction.BUY, 2, size=10)
    matching.market_data.add_candle(_candle(SENT_DAY, low=1.5, high=1.5, close=1.5))
    matching.submit(stop)
    assert engine.cash[BUYER] == Decimal("980")

    _tick(matching, _candle(NEXT_DAY, low=1.5, high=30, close=30))

    canceled = [event for event in sent if event["event"] == "order_canceled"]
    assert len(canceled) == 1
    assert "ninguém vendia até R$ 2,00" in canceled[0]["payload"]["reason"]
    assert matching.order_book.find(stop.id) is None
    assert engine.cash[BUYER] == Decimal("1000")
    assert matching.broker.get_positions(BUYER).get("ABCD") is None


def test_touches_trigger_by_direction():
    fall = _stop(BUYER, OrderAction.SELL, 18)
    fall.direction = TriggerDirection.FALL
    rise = _stop(BUYER, OrderAction.BUY, 22)
    rise.direction = TriggerDirection.RISE
    assert touches_trigger(fall, _candle(NEXT_DAY, low=18, high=21))
    assert not touches_trigger(fall, _candle(NEXT_DAY, low=18.01, high=30))
    assert touches_trigger(rise, _candle(NEXT_DAY, low=10, high=22))
    assert not touches_trigger(rise, _candle(NEXT_DAY, low=10, high=21.99))
