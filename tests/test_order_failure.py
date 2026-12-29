# ruff: noqa: F811
"""A falha no meio de uma ordem: a reserva volta, o que executou vale e o negócio acontece inteiro ou não acontece."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from decimal import Decimal
from typing import Any

import pytest

from backend.core import repository
from backend.core.enum import (
    CashflowEventType,
    EquityEventType,
    OrderAction,
    OrderStatus,
)
from backend.core.exceptions import (
    CounterpartyRefusedError,
    InsufficentCashError,
    InsufficentPositionError,
    LeverageLimitError,
)
from backend.core.exceptions.http_exceptions import (
    ConflictError,
    UnprocessableEntityError,
)
from backend.core.maker_account import MakerAccount
from backend.core.runtime.event_manager import EventManager
from backend.core.venture_account import VentureAccount, VentureCashEvents
from backend.features.variable_income.broker import Broker
from backend.features.variable_income.entities.candle import Candle
from backend.features.variable_income.entities.order import (
    FUND_ISSUER_CLIENT_ID,
    MARKET_CLIENT_ID,
    MARKET_MAKER_CLIENT_ID,
    LimitOrder,
    Order,
    StopOrder,
)
from backend.features.variable_income.leverage import RESERVED_SHARES_REFUSAL
from backend.features.variable_income.market_liquidity import MarketLiquidity
from backend.features.variable_income.matching_engine import MatchingEngine
from tests.fakes import client
from tests.test_broker import BUYER, SELLER, _broker, _limit, _market, history  # noqa: F401
from tests.test_fund_simulation import empty_match
from tests.test_leverage import (
    PLAYER,
    TICKER,
    LeverageEngine,
)
from tests.test_leverage import _limit as _leverage_limit
from tests.test_oco_orders import _long_pair
from tests.test_simulation_loader import started  # noqa: F401
from tests.test_stop_orders import (
    NEXT_DAY,
    SENT_DAY,
    _candle,
    _engine,
    _own_shares,
    _stop,
    _tick,
    sent,  # noqa: F401
)

BUY = OrderAction.BUY
SELL = OrderAction.SELL
OTHER = client("other")
# A liquidez de verdade do pregão, que a fixture `sent` desliga
DAILY_LIQUIDITY = MarketLiquidity.refresh


class BoomError(RuntimeError):
    """A falha provocada pelo teste."""


def _fail_the_book(monkeypatch: pytest.MonkeyPatch, matching: MatchingEngine) -> None:
    """A ordem falha depois da reserva e antes de qualquer execução."""

    def fail(_order: Order) -> Decimal:
        raise BoomError

    monkeypatch.setattr(matching, "_consume_book", fail)


def _fail_the_second_trade(
    monkeypatch: pytest.MonkeyPatch,
    broker: Broker,
    error: Callable[[], Exception] = BoomError,
) -> None:
    """A primeira contraparte executa e a segunda falha."""
    execute = broker.execute_trade
    calls: list[None] = []

    def fail_on_second(**kwargs: Any) -> None:
        calls.append(None)
        if len(calls) > 1:
            raise error()
        execute(**kwargs)

    monkeypatch.setattr(broker, "execute_trade", fail_on_second)


def _assert_withdrawn(matching: MatchingEngine, order: LimitOrder) -> None:
    assert order.status is OrderStatus.CANCELED
    assert order.remaining == 0
    assert matching.order_book.find(order.id) is None
    assert matching.broker.reserved_cash_of(order.client_id) == 0
    position = matching.broker.get_positions(order.client_id).get(order.ticker)
    assert position is None or position.reserved == 0


def _cancellations(sent: list[dict[str, Any]], order: Order) -> list[tuple[int, str]]:
    """A quantidade e o motivo de cada aviso de cancelamento da ordem."""
    return [
        (int(Decimal(event["payload"]["quantity"])), event["payload"]["reason"])
        for event in sent
        if event["event"] == "order_canceled"
        and event["payload"]["order_id"] == order.id
    ]


def _updates(sent: list[dict[str, Any]], order: Order) -> list[str]:
    return [
        event["payload"]["order"]["status"]
        for event in sent
        if event["event"] == f"order_updated:{order.ticker}"
        and event["payload"]["order"]["id"] == order.id
    ]


@pytest.mark.parametrize("action", [BUY, SELL])
def test_a_limit_order_that_fails_before_executing_returns_the_whole_reserve(
    history, sent, monkeypatch: pytest.MonkeyPatch, action: OrderAction
):
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    client_id = BUYER if action is BUY else SELLER
    order = _limit(client_id, action, 12, 10)
    _fail_the_book(monkeypatch, matching)

    with pytest.raises(BoomError):
        matching.submit(order)

    _assert_withdrawn(matching, order)
    assert engine.cash[BUYER] == 1000
    assert matching.broker.get_available_position(SELLER, "ABCD") == 10
    assert _updates(sent, order) == [OrderStatus.CANCELED.value]


@pytest.mark.parametrize(
    ("action", "buyer_cash", "seller_shares"),
    [(BUY, 1000 - 40, 10), (SELL, 1000, 6)],
)
def test_a_partial_limit_order_that_fails_keeps_what_executed(
    history,
    sent,
    monkeypatch: pytest.MonkeyPatch,
    action: OrderAction,
    buyer_cash: int,
    seller_shares: int,
):
    """Quatro ações executam antes da falha: a devolução cobre as seis que sobraram."""
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    opposite = SELL if action is BUY else BUY
    for _ in range(2):
        matching.order_book.add(_limit(MARKET_CLIENT_ID, opposite, 10, 4))
    order = _limit(BUYER if action is BUY else SELLER, action, 10, 10)
    _fail_the_second_trade(monkeypatch, matching.broker)

    with pytest.raises(BoomError):
        matching.submit(order)

    _assert_withdrawn(matching, order)
    assert order.executed == 4
    assert engine.cash[BUYER] == buyer_cash
    assert matching.broker.get_available_position(SELLER, "ABCD") == seller_shares
    if action is BUY:
        assert matching.broker.get_positions(BUYER)["ABCD"].size == 4
    else:
        assert engine.cash[SELLER] == 40


@pytest.mark.parametrize("market", [False, True])
def test_a_counterparty_without_the_shares_leaves_the_book_and_the_next_one_executes(
    history, sent, market: bool
):
    matching, engine = _engine(buyer="1000")
    # A venda entra no livro sem as ações que a cobririam
    maker = _limit(SELLER, SELL, 10, 10)
    matching.order_book.add(maker)
    matching.order_book.add(_limit(MARKET_CLIENT_ID, SELL, 10, 10))
    taker = _market(BUYER, BUY, 10) if market else _limit(BUYER, BUY, 10, 10)

    matching.submit(taker)

    assert taker.status is OrderStatus.EXECUTED
    assert engine.cash[BUYER] == 900
    assert engine.cash[SELLER] == 0
    assert matching.broker.get_positions(BUYER)["ABCD"].size == 10
    assert (maker.remaining, maker.status) == (0, OrderStatus.CANCELED)
    assert matching.order_book.find(maker.id) is None
    assert _cancellations(sent, maker) == [
        (10, "Posição insuficiente para completar a operação")
    ]


def test_a_buyer_with_only_broken_counterparties_finds_no_liquidity(history, sent):
    matching, engine = _engine(buyer="1000")
    matching.order_book.add(_limit(SELLER, SELL, 10, 10))

    with pytest.raises(ConflictError, match="Sem liquidez"):
        matching.submit(_market(BUYER, BUY, 10))

    assert engine.cash[BUYER] == 1000
    assert matching.order_book.get_orders("ABCD") == []


@pytest.mark.usefixtures("history", "indicators")
def test_the_day_goes_on_when_the_pending_margin_buy_lost_its_cash(
    sent, monkeypatch: pytest.MonkeyPatch
):
    """O caixa ficou negativo e a liquidez do pregão alcança a compra: ela sai do livro e o dia termina."""
    monkeypatch.setattr(MarketLiquidity, "refresh", DAILY_LIQUIDITY)
    matching, engine, order = _leveraged(BUY)
    matching.submit(order)
    engine.cash[PLAYER] = Decimal(-500)
    matching.market_data.add_candle(
        Candle(
            ticker=TICKER,
            price_date=NEXT_DAY,
            open=30,
            high=35,
            low=25,
            close=30,
            volume=100_000,
        )
    )

    matching.on_tick(TICKER)

    assert order.status is OrderStatus.CANCELED
    assert matching.order_book.find(order.id) is None
    # A metade reservada dos R$ 400 volta ao caixa
    assert engine.cash[PLAYER] == -300
    assert TICKER not in engine.broker.get_positions(PLAYER)
    assert _cancellations(sent, order) == [
        (10, "Saldo insuficiente para completar a operação")
    ]


@pytest.mark.parametrize(
    "counterparty", [MARKET_MAKER_CLIENT_ID, FUND_ISSUER_CLIENT_ID]
)
def test_a_synthetic_counterparty_that_cannot_sell_leaves_the_buyer_untouched(
    history, counterparty
):
    """O formador sem estoque e a oferta sem saldo recusam antes de o comprador pagar."""
    broker, engine = _broker(buyer="1000")
    account = MakerAccount(quotas=Decimal(10))
    if counterparty == FUND_ISSUER_CLIENT_ID:
        account = VentureAccount(
            quotas=Decimal(10),
            client_id=OTHER,
            cash_events=VentureCashEvents(*[CashflowEventType.FUND_OFFER_PROCEEDS] * 4),
        )
    broker.maker_accounts["ABCD"] = account

    with pytest.raises((CounterpartyRefusedError, ValueError)):
        broker.execute_trade(
            taker_order=_limit(BUYER, BUY, 10, 10),
            maker_order=_limit(counterparty, SELL, 10, 10),
            size=Decimal(10),
            price=10,
        )

    assert engine.cash[BUYER] == 1000
    assert broker.get_positions(BUYER) == {}


def _leveraged(
    action: OrderAction,
) -> tuple[MatchingEngine, LeverageEngine, LimitOrder]:
    engine = LeverageEngine("1000")
    matching = MatchingEngine(engine.broker)
    order = _leverage_limit(action, 40, 10, client_id=PLAYER, leveraged=True)
    return matching, engine, order


@pytest.mark.usefixtures("history", "indicators")
@pytest.mark.parametrize("action", [BUY, SELL])
def test_a_leveraged_limit_order_that_fails_returns_the_margin(
    monkeypatch: pytest.MonkeyPatch, action: OrderAction
):
    matching, engine, order = _leveraged(action)
    _fail_the_book(monkeypatch, matching)

    with pytest.raises(BoomError):
        matching.submit(order)

    _assert_withdrawn(matching, order)
    assert engine.cash[PLAYER] == 1000


@pytest.mark.usefixtures("history", "indicators")
@pytest.mark.parametrize("action", [BUY, SELL])
def test_a_partial_leveraged_limit_order_that_fails_keeps_what_executed(
    monkeypatch: pytest.MonkeyPatch, action: OrderAction
):
    """Quatro ações a R$ 40 abrem a operação com R$ 80 do jogador; o resto da reserva volta."""
    matching, engine, order = _leveraged(action)
    opposite = SELL if action is BUY else BUY
    for _ in range(2):
        matching.order_book.add(_leverage_limit(opposite, 40, 4))
    _fail_the_second_trade(monkeypatch, engine.broker)

    with pytest.raises(BoomError):
        matching.submit(order)

    _assert_withdrawn(matching, order)
    assert engine.cash[PLAYER] == 920
    assert engine.broker.get_positions(PLAYER)[TICKER].size == (
        4 if action is BUY else -4
    )


@pytest.mark.usefixtures("history", "indicators")
def test_a_leveraged_buy_without_the_margin_leaves_both_sides_untouched():
    """A compra com margem que o caixa negativo não cobre recusa antes de o vendedor entregar."""
    matching, engine, maker = _leveraged(BUY)
    matching.submit(maker)
    engine.cash[PLAYER] = Decimal(-500)
    account = MakerAccount(quotas=Decimal(10), maker_quotas=Decimal(10))
    engine.broker.maker_accounts[TICKER] = account
    taker = _leverage_limit(SELL, 40, 10, client_id=MARKET_MAKER_CLIENT_ID)

    with pytest.raises(CounterpartyRefusedError):
        engine.broker.execute_trade(
            taker_order=taker, maker_order=maker, size=Decimal(10), price=40
        )

    assert (account.maker_quotas, account.maker_cash) == (10, 0)
    assert engine.cash[PLAYER] == -500
    assert TICKER not in engine.broker.get_positions(PLAYER)


def test_the_exit_pair_that_fails_returns_its_single_reservation(
    history, sent, monkeypatch: pytest.MonkeyPatch
):
    _own_shares(history)
    matching, _ = _engine()
    _fail_the_book(monkeypatch, matching)

    with pytest.raises(BoomError):
        _long_pair(matching)

    assert matching.order_book.orders_of(SELLER) == []
    assert matching.broker.get_available_position(SELLER, "ABCD") == 10


def _fired_stop_limit(matching: MatchingEngine, action: OrderAction):
    """O stop limitado armado com a reserva feita, e a vela que o dispara."""
    if action is BUY:
        stop = _stop(BUYER, BUY, 22, limit=23)
        candle = _candle(NEXT_DAY, low=20, high=22.5)
    else:
        stop = _stop(SELLER, SELL, 18, limit=17)
        candle = _candle(NEXT_DAY, low=17.5, high=20)
    matching.submit(stop)
    return stop, candle


@pytest.mark.parametrize("action", [BUY, SELL])
def test_a_fired_stop_limit_that_fails_before_executing_returns_the_whole_reserve(
    history, sent, monkeypatch: pytest.MonkeyPatch, action: OrderAction
):
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    stop, candle = _fired_stop_limit(matching, action)
    _fail_the_book(monkeypatch, matching)

    with pytest.raises(BoomError):
        _tick(matching, candle)

    assert matching.order_book.find(stop.id) is None
    assert matching.broker.reserved_cash_of(stop.client_id) == 0
    assert engine.cash[BUYER] == 1000
    assert matching.broker.get_available_position(SELLER, "ABCD") == 10
    assert _updates(sent, stop)[-1] == OrderStatus.CANCELED.value


@pytest.mark.parametrize(
    ("action", "price", "buyer_cash", "seller_cash", "seller_shares"),
    [(BUY, 22, 1000 - 88, 0, 10), (SELL, 18, 1000, 72, 6)],
)
def test_a_fired_stop_limit_that_fails_after_a_partial_execution_keeps_what_executed(
    history,
    sent,
    monkeypatch: pytest.MonkeyPatch,
    action: OrderAction,
    price: int,
    buyer_cash: int,
    seller_cash: int,
    seller_shares: int,
):
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    stop, candle = _fired_stop_limit(matching, action)
    for _ in range(2):
        opposite = SELL if action is BUY else BUY
        matching.order_book.add(_limit(MARKET_CLIENT_ID, opposite, price, 4))
    _fail_the_second_trade(monkeypatch, matching.broker)

    with pytest.raises(BoomError):
        _tick(matching, candle)

    assert matching.order_book.find(stop.id) is None
    assert matching.broker.reserved_cash_of(stop.client_id) == 0
    assert engine.cash[BUYER] == buyer_cash
    assert engine.cash[SELLER] == seller_cash
    assert matching.broker.get_available_position(SELLER, "ABCD") == seller_shares


def _last_order(
    sent: list[dict[str, Any]], order: Order
) -> tuple[str, Decimal, Decimal]:
    """O estado, o tamanho e o restante no último aviso da ordem."""
    last = [
        event["payload"]["order"]
        for event in sent
        if event["event"] == f"order_updated:{order.ticker}"
        and event["payload"]["order"]["id"] == order.id
    ][-1]
    return last["status"], Decimal(last["size"]), Decimal(last["remaining"])


@pytest.mark.parametrize(
    "refusal",
    [
        InsufficentCashError,
        InsufficentPositionError,
        LeverageLimitError,
        UnprocessableEntityError,
    ],
)
def test_a_stop_refused_after_a_partial_execution_closes_at_what_executed(
    history, sent, monkeypatch: pytest.MonkeyPatch, refusal: type[Exception]
):
    _own_shares(history)
    matching, engine = _engine()
    stop = _stop(SELLER, SELL, 18)
    matching.submit(stop)
    for _ in range(2):
        matching.order_book.add(_limit(MARKET_CLIENT_ID, BUY, 18, 4))
    _fail_the_second_trade(monkeypatch, matching.broker, lambda: refusal("O motivo"))

    _tick(matching, _candle(NEXT_DAY, low=17.5, high=20))

    assert _last_order(sent, stop) == (OrderStatus.EXECUTED.value, 4, 0)
    assert _cancellations(sent, stop) == [(6, "O stop executou 4 de 10. O motivo")]
    position = matching.broker.get_positions(SELLER)["ABCD"]
    assert (position.size, position.reserved, position.free) == (6, 0, 6)
    assert engine.cash[SELLER] == 72


def test_a_buy_stop_that_reaches_a_seller_without_the_shares_closes_at_what_executed(
    history, sent
):
    matching, engine = _engine(buyer="1000")
    stop = _stop(BUYER, BUY, 22)
    matching.submit(stop)
    matching.order_book.add(_limit(MARKET_CLIENT_ID, SELL, 22, 4))
    # A segunda venda está no livro sem as ações que a cobririam
    matching.order_book.add(_limit(SELLER, SELL, 22, 4))

    _tick(matching, _candle(NEXT_DAY, low=20, high=22.5))

    assert _last_order(sent, stop) == (OrderStatus.EXECUTED.value, 4, 0)
    assert _cancellations(sent, stop) == [
        (6, "O stop executou 4 de 10. Acabou a oferta de venda no mercado")
    ]
    assert engine.cash[BUYER] == 1000 - 88
    assert matching.broker.get_positions(BUYER)["ABCD"].size == 4


def test_a_stop_that_runs_out_of_the_trigger_budget_says_so(history, sent):
    """O teto é o gatilho vezes a quantidade (R$ 220): a R$ 30 ele paga 7 das 10 ações."""
    matching, _ = _engine(buyer="1000")
    stop = _stop(BUYER, BUY, 22)
    matching.submit(stop)
    matching.order_book.add(_limit(MARKET_CLIENT_ID, SELL, 30, 10))

    _tick(matching, _candle(NEXT_DAY, low=30, high=30))

    status, size, _ = _last_order(sent, stop)
    assert (status, size) == (OrderStatus.EXECUTED.value, 7)
    assert _cancellations(sent, stop) == [
        (3, "O stop executou 7 de 10. O dinheiro da ordem não cobria o resto")
    ]


@pytest.mark.usefixtures("history", "indicators")
def test_a_stop_refused_by_the_shares_in_other_orders_does_not_stop_the_day(sent):
    """O stop de 14 passa das 10 ações da carteira; as 4 compradas depois estão noutra ordem, e ele sai com o motivo."""
    engine = LeverageEngine("1000")
    matching = MatchingEngine(engine.broker)
    matching.market_data.add_candle(
        replace(_candle(SENT_DAY, low=20, high=20), ticker=TICKER)
    )
    engine.broker.receive_position(PLAYER, TICKER, Decimal(10), Decimal(20))
    stop = StopOrder(
        placed_on=SENT_DAY,
        client_id=PLAYER,
        ticker=TICKER,
        size=Decimal(14),
        action=SELL,
        trigger_price=18,
        leveraged=True,
    )
    matching.submit(stop)
    engine.broker.receive_position(PLAYER, TICKER, Decimal(4), Decimal(20))
    matching.submit(_leverage_limit(SELL, 30, 4, client_id=PLAYER))
    matching.order_book.add(_leverage_limit(BUY, 18, 14))
    matching.market_data.add_candle(
        replace(_candle(NEXT_DAY, low=17.5, high=20), ticker=TICKER)
    )

    matching.on_tick(TICKER)

    assert _last_order(sent, stop)[0] == OrderStatus.CANCELED.value
    assert _cancellations(sent, stop) == [(14, RESERVED_SHARES_REFUSAL)]
    assert engine.cash[PLAYER] == 1000
    assert engine.broker.get_available_position(PLAYER, TICKER) == 10


def test_a_fired_stop_limit_that_is_refused_does_not_stop_the_day(
    history, sent, monkeypatch: pytest.MonkeyPatch
):
    _own_shares(history)
    matching, engine = _engine(buyer="1000")
    stop, candle = _fired_stop_limit(matching, SELL)
    for _ in range(2):
        matching.order_book.add(_limit(MARKET_CLIENT_ID, BUY, 18, 4))
    _fail_the_second_trade(
        monkeypatch, matching.broker, lambda: InsufficentPositionError("O motivo")
    )

    _tick(matching, candle)

    assert matching.order_book.find(stop.id) is None
    assert engine.cash[SELLER] == 72
    assert matching.broker.get_available_position(SELLER, "ABCD") == 6
    assert _cancellations(sent, stop) == [(6, "O motivo")]


@pytest.mark.parametrize(("fills", "left"), [(4, 6), (12, 0)])
def test_a_pair_that_fails_to_grow_discounts_what_the_target_sold(
    history, sent, monkeypatch: pytest.MonkeyPatch, fills: int, left: int
):
    """O par de 10 tenta crescer para 15 e o alvo vende uma parte antes da falha."""
    history({"seller": [(EquityEventType.BUY, "8", 15)]})
    matching, _ = _engine()
    target, protection = _long_pair(matching)
    for _ in range(2):
        matching.order_book.add(_limit(MARKET_CLIENT_ID, BUY, 21, fills))
    _fail_the_second_trade(monkeypatch, matching.broker)

    with pytest.raises(BoomError):
        matching._grow_pair(target, protection, Decimal(5), 21, 18)

    position = matching.broker.get_positions(SELLER)["ABCD"]
    assert (position.size, position.reserved) == (15 - fills, left)
    assert (target.executed, target.remaining, protection.remaining) == (
        fills,
        left,
        left,
    )
    in_book = matching.order_book.orders_of(SELLER)
    if left > 0:
        assert {order.id for order in in_book} == {target.id, protection.id}
        assert (target.size, protection.size) == (10, left)
    else:
        assert in_book == []
        assert target.status is OrderStatus.EXECUTED
        assert protection.status is OrderStatus.CANCELED


def test_a_protection_refused_after_a_partial_execution_shrinks_the_target_by_it(
    history, sent, monkeypatch: pytest.MonkeyPatch
):
    """A proteção vende 4 das 10 ações: o alvo segue no livro segurando as 6 que sobraram."""
    _own_shares(history)
    matching, engine = _engine()
    target, protection = _long_pair(matching)
    for _ in range(2):
        matching.order_book.add(_limit(MARKET_CLIENT_ID, BUY, 18, 4))
    _fail_the_second_trade(monkeypatch, matching.broker, InsufficentPositionError)

    _tick(matching, _candle(NEXT_DAY, low=17.5, high=20))

    assert _last_order(sent, protection) == (OrderStatus.EXECUTED.value, 4, 0)
    assert (target.size, target.remaining) == (6, 6)
    assert matching.order_book.find(target.id) is target
    position = matching.broker.get_positions(SELLER)["ABCD"]
    assert (position.size, position.reserved, position.free) == (6, 6, 0)
    assert engine.cash[SELLER] == 72


@pytest.mark.usefixtures("started")
def test_the_balance_read_back_from_the_events_keeps_the_cash_of_a_failed_order(
    monkeypatch: pytest.MonkeyPatch,
):
    """A reserva e a devolução são gravadas: o saldo da retomada é o de antes do envio."""
    sim, ana = empty_match()
    EventManager.flush()
    before = repository.user.get_user_balance(sim.settings.id, ana.id)
    order = LimitOrder(
        client_id=ana.client_id,
        ticker="BANK_A",
        price=1.0,
        size=Decimal(10),
        action=BUY,
        placed_on=sim._current_date,
    )
    _fail_the_book(monkeypatch, sim._engine.matching_engine)

    with pytest.raises(BoomError):
        sim.create_order(order)

    assert sim._engine.get_cash(ana.client_id) == before
    assert repository.user.get_user_balance(sim.settings.id, ana.id) == before
