# ruff: noqa: F811
"""Ordem OCO: o alvo (limitada) e a proteção (stop) de uma posição, em que a execução de uma cancela a outra."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import Any

import pytest

import backend.features.variable_income.matching_engine as me
from backend.core.enum import OrderAction, OrderStatus
from backend.core.exceptions import InsufficentPositionError
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.features.variable_income.entities.candle import Candle
from backend.features.variable_income.entities.order import (
    MARKET_CLIENT_ID,
    LimitOrder,
    MarketOrder,
    StopOrder,
)
from backend.features.variable_income.matching_engine import (
    PAIR_PROTECTION_FIRED_REASON,
    PAIR_TARGET_FILLED_REASON,
    MatchingEngine,
)
from backend.features.variable_income.order_book import OrderBook
from tests.test_broker import BUYER, SELLER, history  # noqa: F401
from tests.test_leverage import (
    OPENED,
    PLAYER,
    TICKER,
    LeverageEngine,
    isolated,  # noqa: F401
    open_margin,
    open_short,
)
from tests.test_stop_orders import (
    NEXT_DAY,
    SENT_DAY,
    _candle,
    _engine,
    _own_shares,
    _resting,
    _tick,
    sent,  # noqa: F401
)

GROUP = "pair-1"


def _pair(
    client_id,
    action: OrderAction,
    *,
    target: float,
    trigger: float,
    size: int = 10,
    limit: float | None = None,
    ticker: str = "ABCD",
    day=SENT_DAY,
) -> tuple[LimitOrder, StopOrder]:
    """O alvo e a proteção do mesmo par, no formato que a rota monta."""
    common: dict[str, Any] = {
        "placed_on": day,
        "client_id": client_id,
        "ticker": ticker,
        "size": Decimal(size),
        "action": action,
        "group_id": GROUP,
    }
    return (
        LimitOrder(price=target, **common),
        StopOrder(trigger_price=trigger, price=limit, **common),
    )


def _market_buy(client_id, size: int) -> MarketOrder:
    return MarketOrder(
        placed_on=SENT_DAY,
        client_id=client_id,
        ticker="ABCD",
        size=Decimal(size),
        action=OrderAction.BUY,
    )


def _canceled_reasons(sent: list[dict[str, Any]]) -> list[str]:
    return [
        event["payload"]["reason"]
        for event in sent
        if event["event"] == "order_canceled"
    ]


def _long_pair(matching: MatchingEngine, **kwargs) -> tuple[LimitOrder, StopOrder]:
    """O vendedor com 10 ações protege a posição: alvo a R$ 25,00 e proteção a R$ 18,00."""
    target, protection = _pair(
        SELLER, OrderAction.SELL, target=25, trigger=18, **kwargs
    )
    matching.submit_pair(target, protection)
    return target, protection


def test_the_pair_enters_the_book_with_a_single_reservation(history, sent):
    """As duas pernas protegem as mesmas 10 ações: a reserva é uma só e mora no alvo."""
    _own_shares(history)
    matching, _ = _engine()

    target, protection = _long_pair(matching)

    assert matching.order_book.find(target.id) is target
    assert matching.order_book.find(protection.id) is protection
    assert matching.broker.get_positions(SELLER)["ABCD"].reserved == 10
    assert matching.broker.get_available_position(SELLER, "ABCD") == 0
    assert target.to_dto().group_id == protection.to_dto().group_id == GROUP


def test_target_executed_cancels_the_protection_and_frees_the_reservation(
    history, sent
):
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    target, protection = _long_pair(matching)

    matching.submit(_market_buy(BUYER, 10))

    assert target.status is OrderStatus.EXECUTED
    assert protection.status is OrderStatus.CANCELED
    assert matching.order_book.find(protection.id) is None
    assert engine.cash[SELLER] == Decimal("250")
    assert matching.broker.get_positions(SELLER).get("ABCD") is None
    assert _canceled_reasons(sent) == [PAIR_TARGET_FILLED_REASON]


def test_protection_fired_cancels_the_target_and_frees_the_reservation(history, sent):
    _own_shares(history)
    matching, engine = _engine()
    target, protection = _long_pair(matching)
    _resting(matching, MARKET_CLIENT_ID, OrderAction.BUY, 17, 10)

    _tick(matching, _candle(NEXT_DAY, low=17.5, high=19.5, close=18.5))

    assert matching.order_book.find(protection.id) is None
    assert target.status is OrderStatus.CANCELED
    assert matching.order_book.find(target.id) is None
    assert engine.cash[SELLER] == Decimal("170")
    assert matching.broker.get_positions(SELLER).get("ABCD") is None
    assert _canceled_reasons(sent) == [PAIR_PROTECTION_FIRED_REASON]


def test_partial_target_shrinks_the_protection_by_the_same_quantity(history, sent):
    """O alvo vendeu 4: a proteção passa a cobrir só as 6 que sobraram e dispara por elas."""
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    target, protection = _long_pair(matching)

    matching.submit(_market_buy(BUYER, 4))

    assert (target.remaining, target.status) == (6, OrderStatus.PARTIAL)
    assert (protection.size, protection.remaining) == (6, 6)
    assert matching.order_book.find(protection.id) is protection
    assert matching.broker.get_available_position(SELLER, "ABCD") == 0

    _resting(matching, MARKET_CLIENT_ID, OrderAction.BUY, 17, 10)
    _tick(matching, _candle(NEXT_DAY, low=17.5, high=19.5, close=18.5))

    assert target.status is OrderStatus.CANCELED
    assert engine.cash[SELLER] == Decimal("100") + Decimal("102")
    assert matching.broker.get_positions(SELLER).get("ABCD") is None


def test_partial_protection_shrinks_the_target_and_it_stays_in_the_book(history, sent):
    """A proteção a mercado vendeu 4: o alvo encolhe para 6, segue no livro e mantém a reserva dessas 6."""
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    target, protection = _long_pair(matching)
    _resting(matching, MARKET_CLIENT_ID, OrderAction.BUY, 17, 4)

    _tick(matching, _candle(NEXT_DAY, low=17.5, high=19.5, close=18.5))

    assert matching.order_book.find(protection.id) is None
    assert matching.order_book.find(target.id) is target
    assert (target.size, target.remaining) == (6, 6)
    assert target.group_id is None
    assert matching.broker.get_positions(SELLER)["ABCD"].reserved == 6
    assert engine.cash[SELLER] == Decimal("68")
    assert matching.broker.get_available_position(SELLER, "ABCD") == 0

    # O alvo avulso executa e leva a posição inteira
    matching.submit(_market_buy(BUYER, 6))

    assert target.status is OrderStatus.EXECUTED
    assert engine.cash[SELLER] == Decimal("68") + Decimal("150")
    assert matching.broker.get_positions(SELLER).get("ABCD") is None


def test_candle_touching_both_legs_fires_only_the_protection(
    history, sent, monkeypatch: pytest.MonkeyPatch
):
    """No pregão que toca o alvo e a proteção, a proteção vence: o alvo não casa com a liquidez nova."""
    _own_shares(history)
    matching, engine = _engine()
    target, protection = _long_pair(matching)

    def liquidity(_self, candle, process):
        # A liquidez do pregão traz uma compra a R$ 26,00 que alcançaria o alvo de R$ 25,00
        process(
            [
                LimitOrder(
                    placed_on=candle.price_date,
                    client_id=MARKET_CLIENT_ID,
                    ticker=candle.ticker,
                    price=26,
                    size=Decimal(10),
                    action=OrderAction.BUY,
                )
            ]
        )

    monkeypatch.setattr(me.MarketLiquidity, "refresh", liquidity)

    _tick(matching, _candle(NEXT_DAY, low=17.5, high=26, close=22))

    assert target.status is OrderStatus.CANCELED
    assert protection.status is OrderStatus.PENDING
    assert matching.order_book.find(protection.id) is None
    assert _canceled_reasons(sent) == [PAIR_PROTECTION_FIRED_REASON]
    # Quem pagou as 10 ações foi a proteção; o alvo não executou
    assert engine.cash[SELLER] == Decimal("260")
    assert matching.broker.get_positions(SELLER).get("ABCD") is None


def test_candle_touching_only_the_target_leaves_the_protection_to_the_liquidity(
    history, sent, monkeypatch: pytest.MonkeyPatch
):
    """Sem tocar a proteção, o alvo casa com a liquidez do pregão como qualquer limitada."""
    _own_shares(history)
    matching, engine = _engine()
    target, protection = _long_pair(matching)

    def liquidity(_self, candle, process):
        process(
            [
                LimitOrder(
                    placed_on=candle.price_date,
                    client_id=MARKET_CLIENT_ID,
                    ticker=candle.ticker,
                    price=26,
                    size=Decimal(10),
                    action=OrderAction.BUY,
                )
            ]
        )

    monkeypatch.setattr(me.MarketLiquidity, "refresh", liquidity)

    _tick(matching, _candle(NEXT_DAY, low=22, high=26, close=25))

    assert target.status is OrderStatus.EXECUTED
    assert protection.status is OrderStatus.CANCELED
    assert engine.cash[SELLER] == Decimal("250")


@pytest.mark.parametrize("leg", ["target", "protection"])
def test_canceling_one_leg_cancels_the_pair(history, sent, leg: str):
    _own_shares(history)
    matching, engine = _engine()
    target, protection = _long_pair(matching)
    chosen = target if leg == "target" else protection

    assert matching.cancel(order_id=chosen.id, client_id=SELLER)

    for order in (target, protection):
        assert order.status is OrderStatus.CANCELED
        assert matching.order_book.find(order.id) is None
    assert matching.broker.get_available_position(SELLER, "ABCD") == 10
    assert engine.cash[SELLER] == 0


def test_cancel_all_of_the_ticker_releases_the_pair_once(history, sent):
    _own_shares(history)
    matching, _ = _engine()
    _long_pair(matching)

    matching.cancel_ticker("ABCD")

    assert matching.broker.get_available_position(SELLER, "ABCD") == 10


def test_stop_limit_protection_fired_cancels_the_target_and_rests_with_the_reservation(
    history, sent
):
    """A proteção limitada vira limitada no livro: o alvo sai e a reserva passa a ser dela."""
    _own_shares(history)
    matching, _ = _engine()
    target, protection = _long_pair(matching, limit=17.5)

    _tick(matching, _candle(NEXT_DAY, low=17.5, high=19.5, close=18.5))

    assert target.status is OrderStatus.CANCELED
    resting = matching.order_book.find(protection.id)
    assert isinstance(resting, LimitOrder)
    assert resting.group_id is None
    assert matching.broker.get_positions(SELLER)["ABCD"].reserved == 10
    assert matching.broker.get_available_position(SELLER, "ABCD") == 0
    assert _canceled_reasons(sent) == [PAIR_PROTECTION_FIRED_REASON]


def test_pair_without_position_is_refused_whole(history, sent):
    matching, _ = _engine()
    target, protection = _pair(SELLER, OrderAction.SELL, target=25, trigger=18)

    with pytest.raises(UnprocessableEntityError, match="não tem ABCD"):
        matching.submit_pair(target, protection)

    assert matching.order_book.find(target.id) is None
    assert matching.order_book.find(protection.id) is None


def test_pair_above_the_position_is_refused_whole(history, sent):
    _own_shares(history)
    matching, _ = _engine()
    target, protection = _pair(SELLER, OrderAction.SELL, target=25, trigger=18, size=11)

    with pytest.raises(InsufficentPositionError):
        matching.submit_pair(target, protection)

    assert matching.order_book.find(target.id) is None
    assert matching.order_book.find(protection.id) is None
    assert matching.broker.get_available_position(SELLER, "ABCD") == 10


@pytest.mark.parametrize(
    ("target", "trigger"),
    [(25, 22), (19, 18), (25, 20), (20, 18)],
    ids=[
        "gatilho acima do preço",
        "alvo abaixo do preço",
        "gatilho no preço",
        "alvo no preço",
    ],
)
def test_pair_with_legs_on_the_wrong_side_of_the_price_is_refused_whole(
    history, sent, target: float, trigger: float
):
    """O preço atual é R$ 20,00: o alvo fica acima e a proteção abaixo, cada um de um lado."""
    _own_shares(history)
    matching, _ = _engine()
    limit, stop = _pair(SELLER, OrderAction.SELL, target=target, trigger=trigger)

    with pytest.raises(UnprocessableEntityError, match="acima de R\\$ 20,00"):
        matching.submit_pair(limit, stop)

    assert matching.order_book.find(limit.id) is None
    assert matching.order_book.find(stop.id) is None
    assert matching.broker.get_available_position(SELLER, "ABCD") == 10


def test_loading_the_positions_again_does_not_reserve_the_pair_twice(history, sent):
    """Recarregar as posições refaz a reserva do alvo e não conta a proteção."""
    _own_shares(history)
    matching, _ = _engine()
    target, _protection = _long_pair(matching)
    broker = matching.broker

    reloaded = broker._load_client_positions(SELLER)

    assert reloaded["ABCD"].reserved == 10
    broker.release_limit_order(target)
    assert broker.get_available_position(SELLER, "ABCD") == 10


def test_order_book_suspend_hides_the_order_from_the_matching_and_resume_restores_it():
    book = OrderBook()
    order = LimitOrder(
        placed_on=SENT_DAY,
        client_id=SELLER,
        ticker="ABCD",
        price=25,
        size=Decimal(10),
        action=OrderAction.SELL,
    )
    book.add(order)

    book.suspend(order)

    assert book.best_sell("ABCD") is None
    assert book.find(order.id) is order

    book.resume(order)

    assert book.best_sell("ABCD") is order


# =========================
# Recompra de quem está vendido
# =========================


def _short_matching(cash: str) -> tuple[LeverageEngine, MatchingEngine]:
    """Vendido em 100 a R$ 40 (garantia de R$ 6.000), com o último fechamento em R$ 40."""
    engine = LeverageEngine("500")
    engine.fixed_broker.daily = Decimal("1500")
    open_short(engine, 100, 40)
    engine.cash[PLAYER] = Decimal(cash)
    engine.prices[TICKER] = Decimal(40)
    matching = MatchingEngine(engine.broker)
    matching.market_data.add_candle(_short_candle(OPENED, low=40, high=40, close=40))
    return engine, matching


def _short_candle(day, *, low: float, high: float, close: float) -> Candle:
    return Candle(
        ticker=TICKER,
        price_date=day,
        open=low,
        high=high,
        low=low,
        close=close,
        volume=1000,
    )


def _short_pair(*, target: float = 30, trigger: float = 44, size: int = 100):
    return _pair(
        PLAYER,
        OrderAction.BUY,
        target=target,
        trigger=trigger,
        size=size,
        ticker=TICKER,
        day=OPENED,
    )


def test_buyback_pair_holds_the_guarantee_once_at_the_highest_price_and_gives_it_back(
    isolated, sent
):
    """Recomprar 100 a até R$ 44 (R$ 4.400) cabe na garantia de R$ 6.000: o caixa não é tocado e a garantia fica presa ao par uma vez só."""
    engine, matching = _short_matching("2500")
    target, protection = _short_pair()

    matching.submit_pair(target, protection)

    assert target.reserve_price == 44
    assert target.reserved_cash == 0
    assert protection.reserved_cash == 0
    assert engine.leverage.counted_cover(PLAYER, TICKER) == 100
    assert engine.cash[PLAYER] == Decimal("2500")

    assert matching.cancel(order_id=protection.id, client_id=PLAYER)

    assert engine.leverage.counted_cover(PLAYER, TICKER) == 0
    assert engine.cash[PLAYER] == Decimal("2500")
    assert matching.order_book.find(target.id) is None


def test_buyback_target_executed_returns_the_reservation_and_cancels_the_protection(
    isolated, sent
):
    engine, matching = _short_matching("2500")
    target, protection = _short_pair()
    matching.submit_pair(target, protection)

    matching.submit(
        MarketOrder(
            placed_on=OPENED,
            client_id=MARKET_CLIENT_ID,
            ticker=TICKER,
            size=Decimal(100),
            action=OrderAction.SELL,
        )
    )

    assert target.status is OrderStatus.EXECUTED
    assert protection.status is OrderStatus.CANCELED
    assert matching.order_book.find(protection.id) is None
    assert TICKER not in engine.broker.get_positions(PLAYER)
    # A recompra a R$ 30,00 paga R$ 3.000; da garantia de R$ 6.000 voltam R$ 4.500, os que estavam em caixa
    assert engine.cash[PLAYER] == Decimal("4000")


def test_buyback_protection_fired_cancels_the_target_and_returns_the_reservation(
    isolated, sent
):
    engine, matching = _short_matching("2500")
    target, protection = _short_pair(target=30, trigger=44)
    matching.submit_pair(target, protection)
    _resting_sell = LimitOrder(
        placed_on=OPENED,
        client_id=MARKET_CLIENT_ID,
        ticker=TICKER,
        price=44,
        size=Decimal(100),
        action=OrderAction.SELL,
    )
    matching.order_book.add(_resting_sell)

    matching.market_data.add_candle(
        _short_candle(OPENED + timedelta(days=1), low=39, high=44.5, close=44)
    )
    matching.on_tick(TICKER)

    assert target.status is OrderStatus.CANCELED
    assert matching.order_book.find(protection.id) is None
    assert TICKER not in engine.broker.get_positions(PLAYER)
    assert _canceled_reasons(sent) == [PAIR_PROTECTION_FIRED_REASON]


def test_buyback_pair_above_the_short_is_refused_whole(isolated, sent):
    engine, matching = _short_matching("2500")
    target, protection = _short_pair(size=101)

    with pytest.raises(UnprocessableEntityError, match="vendid"):
        matching.submit_pair(target, protection)

    assert matching.order_book.find(target.id) is None
    assert matching.order_book.find(protection.id) is None
    assert engine.cash[PLAYER] == Decimal("2500")


# =========================
# A proteção fica do lado de cá da chamada de margem
# =========================


def _margin_matching() -> tuple[LeverageEngine, MatchingEngine]:
    """Comprado com margem em 100 a R$ 40 (chamada a R$ 28,57), com o último fechamento em R$ 40."""
    engine = LeverageEngine("5000")
    engine.fixed_broker.daily = Decimal("1500")
    open_margin(engine, 100, 40)
    engine.prices[TICKER] = Decimal(40)
    matching = MatchingEngine(engine.broker)
    matching.market_data.add_candle(_short_candle(OPENED, low=40, high=40, close=40))
    return engine, matching


def _margin_pair(*, target: float = 50, trigger: float = 35):
    return _pair(
        PLAYER,
        OrderAction.SELL,
        target=target,
        trigger=trigger,
        size=100,
        ticker=TICKER,
        day=OPENED,
    )


@pytest.mark.parametrize("trigger", [46.16, 60], ids=["logo acima", "bem acima"])
def test_buyback_protection_above_the_call_price_is_refused_whole(
    isolated, sent, trigger: float
):
    """A venda a descoberto chamada a R$ 46,15: a proteção que recompra na alta fica abaixo dela."""
    engine, matching = _short_matching("2500")
    target, protection = _short_pair(trigger=trigger)

    with pytest.raises(
        UnprocessableEntityError, match="chamada de margem a R\\$ 46,15"
    ):
        matching.submit_pair(target, protection)

    assert matching.order_book.find(target.id) is None
    assert matching.order_book.find(protection.id) is None
    assert engine.cash[PLAYER] == Decimal("2500")


def test_buyback_protection_below_the_call_price_is_accepted(isolated, sent):
    _engine, matching = _short_matching("2500")
    target, protection = _short_pair(trigger=46.15)

    matching.submit_pair(target, protection)

    assert matching.order_book.find(target.id) is target
    assert matching.order_book.find(protection.id) is protection


@pytest.mark.parametrize("trigger", [28.57, 20], ids=["logo abaixo", "bem abaixo"])
def test_margin_protection_below_the_call_price_is_refused_whole(
    isolated, sent, trigger: float
):
    """A compra com margem chamada a R$ 28,57: a proteção que vende na queda fica acima dela."""
    _engine, matching = _margin_matching()
    target, protection = _margin_pair(trigger=trigger)

    with pytest.raises(
        UnprocessableEntityError, match="chamada de margem a R\\$ 28,57"
    ):
        matching.submit_pair(target, protection)

    assert matching.order_book.find(target.id) is None
    assert matching.order_book.find(protection.id) is None


def test_margin_protection_just_above_the_call_price_is_accepted(isolated, sent):
    _engine, matching = _margin_matching()
    target, protection = _margin_pair(trigger=28.58)

    matching.submit_pair(target, protection)

    assert matching.order_book.find(target.id) is target
    assert matching.order_book.find(protection.id) is protection
