# ruff: noqa: F811
"""Ordem de entrada com alvo e proteção: a saída nasce sozinha com o que a entrada executou."""

from __future__ import annotations

from decimal import Decimal

import pytest

from backend.core.dto.order import AttachedExitDTO, ExitLegDTO
from backend.core.enum import ExitLegMode, OrderAction, OrderStatus
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.features.variable_income.entities.order import (
    MARKET_CLIENT_ID,
    LimitOrder,
    MarketOrder,
    Order,
    StopOrder,
)
from backend.features.variable_income.matching_engine import (
    MatchingEngine,
)
from tests.test_broker import BUYER, history  # noqa: F401
from tests.test_leverage import (
    OPENED,
    PLAYER,
    TICKER,
    LeverageEngine,
    _market,
    _trade,
    isolated,  # noqa: F401
)
from tests.test_oco_orders import _canceled_reasons, _short_candle
from tests.test_stop_orders import (
    NEXT_DAY,
    SENT_DAY,
    _candle,
    _engine,
    _resting,
    sent,  # noqa: F401
)


def _prices(target: float, protection: float) -> AttachedExitDTO:
    return AttachedExitDTO(
        target=ExitLegDTO(mode=ExitLegMode.PRICE, value=target),
        protection=ExitLegDTO(mode=ExitLegMode.PRICE, value=protection),
    )


def _percent(target: float, protection: float) -> AttachedExitDTO:
    return AttachedExitDTO(
        target=ExitLegDTO(mode=ExitLegMode.PERCENT, value=target),
        protection=ExitLegDTO(mode=ExitLegMode.PERCENT, value=protection),
    )


def _buy_market(size: int, attached: AttachedExitDTO) -> MarketOrder:
    return MarketOrder(
        placed_on=SENT_DAY,
        client_id=BUYER,
        ticker="ABCD",
        size=Decimal(size),
        action=OrderAction.BUY,
        attached_exit=attached,
    )


def _buy_limit(price: float, size: int, attached: AttachedExitDTO) -> LimitOrder:
    return LimitOrder(
        placed_on=SENT_DAY,
        client_id=BUYER,
        ticker="ABCD",
        price=price,
        size=Decimal(size),
        action=OrderAction.BUY,
        attached_exit=attached,
    )


def _market_sell(price: float, size: int) -> LimitOrder:
    """A venda do mercado que cruza a compra em repouso do comprador."""
    return LimitOrder(
        placed_on=SENT_DAY,
        client_id=MARKET_CLIENT_ID,
        ticker="ABCD",
        price=price,
        size=Decimal(size),
        action=OrderAction.SELL,
    )


def _pair_of(matching: MatchingEngine, client_id) -> tuple[LimitOrder, StopOrder]:
    """O alvo e a proteção que o jogador tem no livro."""
    orders = matching.order_book.orders_of(client_id)
    targets = [o for o in orders if isinstance(o, LimitOrder) and o.group_id]
    stops = [o for o in orders if isinstance(o, StopOrder)]
    assert len(targets) == 1
    assert len(stops) == 1
    assert targets[0].group_id == stops[0].group_id
    return targets[0], stops[0]


def _others_than(matching: MatchingEngine, entry: Order) -> list[Order]:
    return [o for o in matching.order_book.orders_of(BUYER) if o is not entry]


def test_market_buy_arms_the_pair_with_the_executed_quantity(history, sent):
    history({})
    matching, _ = _engine(buyer="1000")
    _resting(matching, MARKET_CLIENT_ID, OrderAction.SELL, 20, 10)

    matching.submit(_buy_market(10, _prices(25, 18)))

    target, protection = _pair_of(matching, BUYER)
    assert (target.action, target.price, target.size) == (
        OrderAction.SELL,
        25,
        Decimal(10),
    )
    assert (protection.action, protection.trigger_price, protection.size) == (
        OrderAction.SELL,
        18,
        Decimal(10),
    )
    assert matching.broker.get_positions(BUYER)["ABCD"].reserved == 10
    assert matching.broker.get_available_position(BUYER, "ABCD") == 0


def test_partial_execution_arms_the_pair_and_grows_it_with_each_part(history, sent):
    history({})
    matching, _ = _engine(buyer="1000")
    entry = _buy_limit(20, 10, _prices(25, 18))
    matching.submit(entry)
    assert _others_than(matching, entry) == []

    matching.submit(_market_sell(20, 4))

    target, protection = _pair_of(matching, BUYER)
    assert (target.size, protection.size) == (4, 4)
    assert entry.status is OrderStatus.PARTIAL
    assert matching.broker.get_positions(BUYER)["ABCD"].reserved == 4

    matching.submit(_market_sell(20, 6))

    grown_target, grown_protection = _pair_of(matching, BUYER)
    assert (grown_target, grown_protection) == (target, protection)
    assert (target.size, target.remaining) == (10, 10)
    assert (protection.size, protection.remaining) == (10, 10)
    assert matching.broker.get_positions(BUYER)["ABCD"].reserved == 10
    assert entry.status is OrderStatus.EXECUTED


def test_canceled_entry_arms_nothing(history, sent):
    history({})
    matching, engine = _engine(buyer="1000")
    entry = _buy_limit(19, 10, _prices(25, 18))
    matching.submit(entry)
    assert engine.cash[BUYER] == Decimal("810")

    assert matching.cancel(order_id=entry.id, client_id=BUYER)

    assert matching.order_book.orders_of(BUYER) == []
    assert engine.cash[BUYER] == Decimal("1000")
    assert matching.broker.get_positions(BUYER).get("ABCD") is None


def test_entry_canceled_after_a_partial_execution_keeps_the_pair_it_armed(
    history, sent
):
    history({})
    matching, _ = _engine(buyer="1000")
    entry = _buy_limit(20, 10, _prices(25, 18))
    matching.submit(entry)
    matching.submit(_market_sell(20, 4))

    assert matching.cancel(order_id=entry.id, client_id=BUYER)

    target, protection = _pair_of(matching, BUYER)
    assert (target.size, protection.size) == (4, 4)
    assert entry.exit_armed == 4


def test_percent_legs_follow_the_average_execution_price(history, sent):
    """Comprou 4 a R$ 20,00 e 6 a R$ 22,00: a média é R$ 21,20 e o alvo de +10% fica em R$ 23,32."""
    history({})
    matching, _ = _engine(buyer="1000")
    _resting(matching, MARKET_CLIENT_ID, OrderAction.SELL, 20, 4)
    entry = _buy_limit(22, 10, _percent(10, -10))

    matching.submit(entry)

    target, protection = _pair_of(matching, BUYER)
    assert (target.price, protection.trigger_price) == (22.0, 18.0)

    matching.submit(_market_sell(22, 6))

    assert (target.price, protection.trigger_price) == (23.32, 19.08)
    assert (target.size, protection.size) == (10, 10)


def test_entry_with_legs_on_the_wrong_side_of_the_price_is_refused_whole(history, sent):
    """O preço atual é R$ 20,00: a proteção de R$ 21,00 ficaria do lado do ganho."""
    history({})
    matching, engine = _engine(buyer="1000")
    entry = _buy_market(10, _prices(25, 21))

    with pytest.raises(UnprocessableEntityError, match="acima de R\\$ 20,00"):
        matching.submit(entry)

    assert engine.cash[BUYER] == Decimal("1000")
    assert matching.order_book.orders_of(BUYER) == []


def test_plain_sell_cannot_carry_an_attached_exit(history, sent):
    history({})
    matching, _ = _engine(buyer="1000")
    entry = LimitOrder(
        placed_on=SENT_DAY,
        client_id=BUYER,
        ticker="ABCD",
        price=21,
        size=Decimal(1),
        action=OrderAction.SELL,
        attached_exit=_prices(18, 25),
    )

    with pytest.raises(UnprocessableEntityError, match="venda a descoberto"):
        matching.submit(entry)


def test_exit_that_cannot_be_armed_is_dropped_and_the_player_hears_why(history, sent):
    """O preço passou do alvo antes da execução: a posição fica e a saída não nasce."""
    history({})
    matching, _ = _engine(buyer="1000")
    entry = _buy_limit(20, 10, _prices(25, 18))
    matching.submit(entry)
    matching.market_data.add_candle(_candle(NEXT_DAY, low=26, high=27, close=26))

    matching.submit(_market_sell(20, 10))

    assert entry.status is OrderStatus.EXECUTED
    assert entry.attached_exit is None
    assert _others_than(matching, entry) == []
    assert matching.broker.get_positions(BUYER)["ABCD"].size == 10
    [dropped] = [e for e in sent if e["event"] == "attached_exit_dropped"]
    assert dropped["payload"]["order_id"] == entry.id
    assert dropped["payload"]["action"] == "buy"
    assert Decimal(dropped["payload"]["quantity"]) == 10
    assert dropped["payload"]["reason"]
    assert _canceled_reasons(sent) == []


# =========================
# Venda a descoberto
# =========================


def _short_engine() -> tuple[LeverageEngine, MatchingEngine]:
    engine = LeverageEngine("10000")
    engine.prices[TICKER] = Decimal(40)
    matching = MatchingEngine(engine.broker)
    matching.market_data.add_candle(_short_candle(OPENED, low=40, high=40, close=40))
    return engine, matching


def _bid(matching: MatchingEngine, size: int) -> None:
    matching.order_book.add(
        LimitOrder(
            placed_on=OPENED,
            client_id=MARKET_CLIENT_ID,
            ticker=TICKER,
            price=40,
            size=Decimal(size),
            action=OrderAction.BUY,
        )
    )


def _short_entry(size: int, attached: AttachedExitDTO) -> MarketOrder:
    entry = _market(OrderAction.SELL, size, True)
    entry.attached_exit = attached
    return entry


def test_short_sell_arms_the_buyback_pair_with_the_executed_quantity(isolated, sent):
    engine, matching = _short_engine()
    _bid(matching, 10)

    matching.submit(_short_entry(10, _prices(30, 44)))

    target, protection = _pair_of(matching, PLAYER)
    assert (target.action, target.price, target.size) == (
        OrderAction.BUY,
        30,
        Decimal(10),
    )
    assert (protection.action, protection.trigger_price) == (OrderAction.BUY, 44)
    assert engine.broker.get_positions(PLAYER)[TICKER].size == -10


def test_short_sell_percent_profit_lowers_the_price(isolated, sent):
    """Na venda a descoberto o lucro vem da queda: +5% de ganho é R$ 38,00 e -5% de perda é R$ 42,00."""
    _, matching = _short_engine()
    _bid(matching, 10)

    matching.submit(_short_entry(10, _percent(5, -5)))

    target, protection = _pair_of(matching, PLAYER)
    assert (target.price, protection.trigger_price) == (38.0, 42.0)


def test_partial_short_sell_arms_and_grows_the_buyback_pair(isolated, sent):
    _, matching = _short_engine()
    entry = LimitOrder(
        placed_on=OPENED,
        client_id=PLAYER,
        ticker=TICKER,
        price=40,
        size=Decimal(10),
        action=OrderAction.SELL,
        leveraged=True,
        attached_exit=_prices(30, 44),
    )
    matching.submit(entry)

    for size, total in ((4, 4), (6, 10)):
        matching.submit(
            LimitOrder(
                placed_on=OPENED,
                client_id=MARKET_CLIENT_ID,
                ticker=TICKER,
                price=40,
                size=Decimal(size),
                action=OrderAction.BUY,
            )
        )
        target, protection = _pair_of(matching, PLAYER)
        assert (target.size, protection.size) == (total, total)


def test_canceled_short_sell_arms_nothing(isolated, sent):
    engine, matching = _short_engine()
    entry = LimitOrder(
        placed_on=OPENED,
        client_id=PLAYER,
        ticker=TICKER,
        price=45,
        size=Decimal(10),
        action=OrderAction.SELL,
        leveraged=True,
        attached_exit=_prices(30, 50),
    )
    matching.submit(entry)

    assert matching.cancel(order_id=entry.id, client_id=PLAYER)

    assert matching.order_book.orders_of(PLAYER) == []
    assert TICKER not in engine.broker.get_positions(PLAYER)


def test_sale_of_owned_shares_arms_only_the_part_that_opens_the_short(isolated, sent):
    """Tinha 4 ações e vendeu 10: as 4 saem da carteira e só as 6 a descoberto ganham recompra."""
    engine, matching = _short_engine()
    _trade(engine, _market(OrderAction.BUY, 4, False), 40)
    _bid(matching, 10)

    matching.submit(_short_entry(10, _prices(30, 44)))

    target, protection = _pair_of(matching, PLAYER)
    assert (target.size, protection.size) == (6, 6)
    assert engine.broker.get_positions(PLAYER)[TICKER].size == -6
