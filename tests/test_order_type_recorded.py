# ruff: noqa: F811
"""O evento de compra e de venda guarda o tipo da ordem que o originou, para as conquistas de ordem."""

from __future__ import annotations

from decimal import Decimal

from backend.core.dto.events.base_event import BaseEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.enum import EquityEventType, OrderAction, OrderType
from backend.features.variable_income.entities.order import (
    MARKET_CLIENT_ID,
    LimitOrder,
    MarketOrder,
)
from tests.test_broker import BUYER, SELLER, history  # noqa: F401
from tests.test_oco_orders import _long_pair, _market_buy
from tests.test_stop_orders import (
    NEXT_DAY,
    SENT_DAY,
    _candle,
    _engine,
    _own_shares,
    _resting,
    _stop,
    _tick,
    sent,  # noqa: F401
)


def _equity_events(captured: list[BaseEventDTO]) -> list[EquityEventDTO]:
    return [e for e in captured if isinstance(e, EquityEventDTO)]


def _order_types(captured: list[BaseEventDTO], kind: EquityEventType) -> list:
    return [e.order_type for e in _equity_events(captured) if e.event_type is kind]


def test_a_limit_order_that_fills_at_once_records_limit(history, sent, captured_events):
    _own_shares(history)
    matching, _ = _engine()
    _resting(matching, MARKET_CLIENT_ID, OrderAction.BUY, 22, 10)

    matching.submit(
        LimitOrder(
            placed_on=SENT_DAY,
            client_id=SELLER,
            ticker="ABCD",
            price=21,
            size=Decimal(10),
            action=OrderAction.SELL,
        )
    )

    assert _order_types(captured_events, EquityEventType.SELL) == [OrderType.LIMIT]


def test_a_market_order_records_market(history, sent, captured_events):
    _own_shares(history)
    matching, _ = _engine()
    _resting(matching, MARKET_CLIENT_ID, OrderAction.BUY, 22, 10)

    matching.submit(
        MarketOrder(
            placed_on=SENT_DAY,
            client_id=SELLER,
            ticker="ABCD",
            size=Decimal(10),
            action=OrderAction.SELL,
        )
    )

    assert _order_types(captured_events, EquityEventType.SELL) == [OrderType.MARKET]


def test_a_stop_that_fires_records_stop(history, sent, captured_events):
    _own_shares(history)
    matching, _ = _engine()
    _resting(matching, MARKET_CLIENT_ID, OrderAction.BUY, 17, 10)
    matching.submit(_stop(SELLER, OrderAction.SELL, 18))

    _tick(matching, _candle(NEXT_DAY, low=17.5, high=19.5, close=18.5))

    assert _order_types(captured_events, EquityEventType.SELL) == [OrderType.STOP]


def test_a_stop_limit_that_fills_records_stop_limit(history, sent, captured_events):
    matching, _ = _engine(buyer="1000")
    _resting(matching, MARKET_CLIENT_ID, OrderAction.SELL, 22.5, 10)
    matching.submit(_stop(BUYER, OrderAction.BUY, 22, limit=22.5))

    _tick(matching, _candle(NEXT_DAY, low=21, high=23, close=22.8))

    assert _order_types(captured_events, EquityEventType.BUY) == [OrderType.STOP_LIMIT]


def test_the_oco_target_records_limit(history, sent, captured_events):
    _own_shares(history)
    matching, _ = _engine(buyer="1000")
    _long_pair(matching)

    matching.submit(_market_buy(BUYER, 10))

    assert OrderType.LIMIT in _order_types(captured_events, EquityEventType.SELL)


def test_the_oco_protection_records_stop(history, sent, captured_events):
    _own_shares(history)
    matching, _ = _engine()
    _long_pair(matching)
    _resting(matching, MARKET_CLIENT_ID, OrderAction.BUY, 17, 10)

    _tick(matching, _candle(NEXT_DAY, low=17.5, high=19.5, close=18.5))

    assert _order_types(captured_events, EquityEventType.SELL) == [OrderType.STOP]
