from __future__ import annotations

import threading
from datetime import date
from decimal import Decimal

import pytest

from backend.core import repository
from backend.core.dto.events.base_event import BaseEventDTO
from backend.core.dto.events.equity import EquityEventDTO
from backend.core.enum import (
    AssetClass,
    CashflowEventType,
    EquityEventType,
    OrderAction,
    OrderStatus,
)
from backend.core.exceptions import InsufficentCashError, InsufficentPositionError
from backend.core.money import to_decimal
from backend.core.runtime.user_manager import UserManager
from backend.features.variable_income.broker import Broker, load_positions
from backend.features.variable_income.entities.order import (
    MARKET_CLIENT_ID,
    LimitOrder,
    MarketOrder,
)
from backend.features.variable_income.matching_engine import MatchingEngine
from tests.fakes import FakeSimulationEngine, client

SIMULATION_ID = 1
BUYER = client("buyer")
SELLER = client("seller")
MARKET = MARKET_CLIENT_ID

type History = dict[str, list[tuple[EquityEventType, str, int]]]


@pytest.fixture
def history(monkeypatch: pytest.MonkeyPatch, captured_events: list[BaseEventDTO]):
    """Define o histórico de compras/vendas que `load_positions` lê de cada cliente."""

    def _set(by_client: History) -> None:
        player_ids = {client(name): i for i, name in enumerate(by_client, start=1)}
        events = {
            player_ids[client(name)]: [
                EquityEventDTO(
                    simulation_id=1,
                    player_id=player_ids[client(name)],
                    event_date=date(2020, 1, 2),
                    ticker="ABCD",
                    event_type=event_type,
                    price=Decimal(price),
                    quantity=Decimal(quantity),
                    impact_factor=Decimal(1),
                )
                for event_type, price, quantity in trades
            ]
            for name, trades in by_client.items()
        }
        monkeypatch.setattr(
            UserManager,
            "get_player_id",
            lambda client_id: player_ids.get(client_id, 0),
        )
        monkeypatch.setattr(
            repository.portfolio,
            "get_equity_events",
            lambda _simulation_id, player_id: events.get(player_id, []),
        )

    _set({})
    return _set


def _broker(**cash: str) -> tuple[Broker, FakeSimulationEngine]:
    engine = FakeSimulationEngine(
        cash={client(name): Decimal(value) for name, value in cash.items()}
    )
    return Broker(engine, threading.RLock()), engine


def _limit(
    client_id, action: OrderAction, price: float, size: Decimal | int
) -> LimitOrder:
    return LimitOrder(
        placed_on=date(2020, 1, 2),
        client_id=client_id,
        ticker="ABCD",
        price=price,
        size=Decimal(size),
        action=action,
    )


def _market(client_id, action: OrderAction, size: Decimal | int) -> MarketOrder:
    return MarketOrder(
        placed_on=date(2020, 1, 2),
        client_id=client_id,
        ticker="ABCD",
        size=Decimal(size),
        action=action,
    )


def test_to_money_keeps_decimal_text():
    """Preço float vira Decimal pelo texto, sem a expansão binária."""
    assert to_decimal(0.1) == Decimal("0.1")
    assert to_decimal(10.25) == Decimal("10.25")


def test_load_positions_replays_and_drops_closed(history):
    """Reconstrução repete compras e vendas e descarta posição zerada."""
    history(
        {
            "buyer": [
                (EquityEventType.BUY, "10", 10),
                (EquityEventType.BUY, "13", 5),
                (EquityEventType.SELL, "0", 6),
            ]
        }
    )

    position = load_positions(SIMULATION_ID, BUYER)["ABCD"]

    assert position.size == 9
    assert position.avg_price == Decimal("11")
    history({"buyer": [(EquityEventType.BUY, "10", 3), (EquityEventType.SELL, "0", 3)]})
    assert load_positions(SIMULATION_ID, BUYER) == {}


def test_reserve_buy_debits_limit_cost(history):
    """LIMIT BUY reserva o custo pelo preço limite já na entrada."""
    broker, engine = _broker(buyer="1000")

    broker.reserve_limit_order(_limit(BUYER, OrderAction.BUY, 12, 10))

    assert engine.cash[BUYER] == Decimal("880")


def test_reserve_buy_without_cash_is_rejected(history):
    """LIMIT BUY acima do saldo falha e não mexe no caixa."""
    broker, engine = _broker(buyer="100")

    with pytest.raises(InsufficentCashError):
        broker.reserve_limit_order(_limit(BUYER, OrderAction.BUY, 12, 10))

    assert engine.cash[BUYER] == Decimal("100")


def test_reserve_sell_without_position_is_rejected(history):
    """LIMIT SELL sem posição no ativo falha."""
    broker, _ = _broker()

    with pytest.raises(InsufficentPositionError):
        broker.reserve_limit_order(_limit(SELLER, OrderAction.SELL, 10, 1))


def test_reserve_sell_blocks_position_quantity(history):
    """LIMIT SELL bloqueia a quantidade, que deixa de estar disponível."""
    history({"seller": [(EquityEventType.BUY, "8", 10)]})
    broker, _ = _broker()

    broker.reserve_limit_order(_limit(SELLER, OrderAction.SELL, 10, 4))

    assert broker.get_available_position(SELLER, "ABCD") == 6
    with pytest.raises(InsufficentPositionError):
        broker.reserve_limit_order(_limit(SELLER, OrderAction.SELL, 10, 7))


def test_release_buy_refunds_only_remaining(history):
    """Liberar LIMIT BUY devolve o custo só da parte não executada: 6 de 10 executam a R$ 12 e os 4 restantes voltam."""
    broker, engine = _broker(buyer="1000")
    order = _limit(BUYER, OrderAction.BUY, 12, 10)
    broker.reserve_limit_order(order)
    broker.execute_trade(
        taker_order=order,
        maker_order=_limit(MARKET, OrderAction.SELL, 12, 6),
        size=Decimal(6),
        price=12,
    )
    order.remaining = Decimal(4)

    broker.release_limit_order(order)

    assert engine.cash[BUYER] == Decimal("928")


def test_limit_buy_filled_below_limit_refunds_difference(history, captured_events):
    """LIMIT BUY executada abaixo do limite estorna a diferença reservada."""
    broker, engine = _broker(buyer="1000")
    order = _limit(BUYER, OrderAction.BUY, 12, 10)
    broker.reserve_limit_order(order)

    broker.execute_trade(
        taker_order=order,
        maker_order=_limit(MARKET, OrderAction.SELL, 10, 10),
        size=Decimal(10),
        price=10,
    )

    position = broker.get_positions(BUYER)["ABCD"]
    assert engine.cash[BUYER] == Decimal("900")
    assert (position.size, position.avg_price) == (10, Decimal("10"))
    assert len(captured_events) == 1
    assert isinstance(captured_events[0], EquityEventDTO)
    assert captured_events[0].event_type == EquityEventType.BUY
    assert captured_events[0].price == Decimal("10")


def test_market_buy_debits_trade_cost(history):
    """MARKET BUY debita o custo da execução no preço do maker."""
    broker, engine = _broker(buyer="1000")

    broker.execute_trade(
        taker_order=_market(BUYER, OrderAction.BUY, 5),
        maker_order=_limit(MARKET, OrderAction.SELL, 10.5, 5),
        size=Decimal(5),
        price=10.5,
    )

    assert engine.cash[BUYER] == Decimal("947.5")


def test_market_buy_without_cash_is_rejected(history, captured_events):
    """MARKET BUY sem saldo falha antes de mover caixa, posição ou evento."""
    broker, engine = _broker(buyer="40")

    with pytest.raises(InsufficentCashError):
        broker.execute_trade(
            taker_order=_market(BUYER, OrderAction.BUY, 5),
            maker_order=_limit(MARKET, OrderAction.SELL, 10, 5),
            size=Decimal(5),
            price=10,
        )

    assert engine.cash[BUYER] == Decimal("40")
    assert broker.get_positions(BUYER) == {}
    assert captured_events == []


def test_market_sell_beyond_free_quantity_is_rejected(history):
    """MARKET SELL não usa a quantidade reservada por LIMIT SELL."""
    history({"seller": [(EquityEventType.BUY, "8", 10)]})
    broker, _ = _broker()
    broker.reserve_limit_order(_limit(SELLER, OrderAction.SELL, 20, 8))

    with pytest.raises(InsufficentPositionError):
        broker.execute_trade(
            taker_order=_market(SELLER, OrderAction.SELL, 5),
            maker_order=_limit(MARKET, OrderAction.BUY, 10, 5),
            size=Decimal(5),
            price=10,
        )


def test_limit_sell_credits_cash_and_closes_position(history, captured_events):
    """LIMIT SELL total credita o valor, consome a reserva e fecha a posição."""
    history({"seller": [(EquityEventType.BUY, "8", 10)]})
    broker, engine = _broker()
    order = _limit(SELLER, OrderAction.SELL, 11, 10)
    broker.reserve_limit_order(order)

    broker.execute_trade(
        taker_order=order,
        maker_order=_limit(MARKET, OrderAction.BUY, 11, 10),
        size=Decimal(10),
        price=11,
    )

    assert engine.cash[SELLER] == Decimal("110")
    assert broker.get_positions(SELLER) == {}
    assert [e.event_type for e in captured_events if isinstance(e, EquityEventDTO)] == [
        EquityEventType.SELL
    ]


def test_sale_reports_the_gain_over_the_average_price_as_realized(history):
    """Vender 10 a R$ 11 o que custou R$ 8 realiza R$ 30 de ganho; vender abaixo do custo
    realiza perda."""
    history({"seller": [(EquityEventType.BUY, "8", 10)]})
    broker, engine = _broker()
    realized: list[tuple] = []
    engine.on_realized = lambda client_id, kind, amount: realized.append(
        (client_id, kind, amount)
    )
    order = _limit(SELLER, OrderAction.SELL, 11, 10)
    broker.reserve_limit_order(order)

    broker.execute_trade(
        taker_order=order,
        maker_order=_limit(MARKET, OrderAction.BUY, 11, 10),
        size=Decimal(10),
        price=11,
    )

    assert realized == [(SELLER, "sales_gain", Decimal(30))]


def test_market_liquidity_side_has_no_cash_or_events(history, captured_events):
    """Do lado da liquidez sintética não há caixa, posição nem evento."""
    broker, engine = _broker(buyer="1000")

    broker.execute_trade(
        taker_order=_market(BUYER, OrderAction.BUY, 2),
        maker_order=_limit(MARKET, OrderAction.SELL, 10, 2),
        size=Decimal(2),
        price=10,
    )

    assert MARKET not in engine.cash
    assert len(captured_events) == 1


def test_non_positive_size_is_rejected(history):
    """Trade com quantidade zero ou negativa falha."""
    broker, _ = _broker(buyer="1000")

    with pytest.raises(ValueError, match="maior que zero"):
        broker.execute_trade(
            taker_order=_market(BUYER, OrderAction.BUY, 1),
            maker_order=_limit(MARKET, OrderAction.SELL, 10, 1),
            size=Decimal(0),
            price=10,
        )


def test_matching_with_real_broker_conserves_cash_and_shares(history, captured_events):
    """Negócio entre dois jogadores conserva caixa e ações e emite BUY e SELL."""
    history({"seller": [(EquityEventType.BUY, "8", 10)]})
    broker, engine = _broker(buyer="1000")
    matching = MatchingEngine(broker)

    sell = _limit(SELLER, OrderAction.SELL, 10, 10)
    matching.submit(sell)
    matching.submit(_limit(BUYER, OrderAction.BUY, 12, 6))

    buyer_position = broker.get_positions(BUYER)["ABCD"]
    seller_position = broker.get_positions(SELLER)["ABCD"]
    # Comprador reservou 72 a R$ 12 e recebeu de volta 12 por executar a R$ 10
    assert engine.cash[BUYER] == Decimal("940")
    assert engine.cash[SELLER] == Decimal("60")
    assert engine.cash[BUYER] + engine.cash[SELLER] == Decimal("1000")
    assert (buyer_position.size, buyer_position.avg_price) == (6, Decimal("10"))
    assert (seller_position.size, seller_position.reserved) == (4, 4)
    # Taker executa antes do maker
    assert [e.event_type for e in captured_events if isinstance(e, EquityEventDTO)] == [
        EquityEventType.BUY,
        EquityEventType.SELL,
    ]


def test_cancel_pending_limit_returns_reservation(history):
    """Cancelar LIMIT pendente devolve o caixa reservado e tira a ordem do book."""
    broker, engine = _broker(buyer="1000")
    matching = MatchingEngine(broker)
    order = _limit(BUYER, OrderAction.BUY, 12, 10)
    matching.submit(order)

    assert matching.cancel(order_id=order.id, client_id=BUYER)

    assert engine.cash[BUYER] == Decimal("1000")
    assert matching.order_book.find(order.id) is None


def test_cancel_partial_sell_releases_remaining_shares(history):
    history({"seller": [(EquityEventType.BUY, "8", 10)]})
    broker, _ = _broker(buyer="1000")
    matching = MatchingEngine(broker)
    sell = _limit(SELLER, OrderAction.SELL, 10, 10)
    matching.submit(sell)
    matching.submit(_limit(BUYER, OrderAction.BUY, 12, 6))
    assert broker.get_available_position(SELLER, "ABCD") == 0
    assert matching.cancel(order_id=sell.id, client_id=SELLER)
    assert broker.get_available_position(SELLER, "ABCD") == 4
    assert matching.order_book.find(sell.id) is None
    assert not matching.cancel(order_id=sell.id, client_id=SELLER)


def test_cancel_partial_buy_refunds_only_unexecuted_reservation(history):
    broker, engine = _broker(buyer="1000")
    matching = MatchingEngine(broker)
    matching.submit(_limit(MARKET, OrderAction.SELL, 10, 6))
    buy = _limit(BUYER, OrderAction.BUY, 12, 10)
    matching.submit(buy)
    assert buy.remaining == 4
    assert matching.cancel(order_id=buy.id, client_id=BUYER)
    assert engine.cash[BUYER] == Decimal("940")  # 1000 - 6 ações a 10
    assert broker.get_positions(BUYER)["ABCD"].size == 6


def test_cancel_all_returns_every_reservation_and_skips_market_liquidity(history):
    """Parar a partida cancela as ordens dos jogadores; a liquidez sintética fica."""
    history({"seller": [(EquityEventType.BUY, "8", 10)]})
    broker, engine = _broker(buyer="1000")
    matching = MatchingEngine(broker)
    buy = _limit(BUYER, OrderAction.BUY, 12, 10)
    sell = _limit(SELLER, OrderAction.SELL, 20, 10)
    liquidity = _limit(MARKET, OrderAction.SELL, 30, 5)
    for order in (buy, sell, liquidity):
        matching.submit(order)
    assert engine.cash[BUYER] == Decimal("880")

    assert matching.cancel_all() == 2

    assert engine.cash[BUYER] == Decimal("1000")
    assert broker.get_available_position(SELLER, "ABCD") == 10
    assert matching.order_book.find(liquidity.id) is liquidity
    assert matching.order_book.orders_of(BUYER) == []


def test_fractional_quantity_moves_cash_and_position_exactly(history):
    """Cripto negocia fração: caixa e posição acompanham a quantidade em oito casas."""
    broker, engine = _broker(buyer="100000")
    order = _market(BUYER, OrderAction.BUY, Decimal("0.12345678"))

    broker.execute_trade(
        taker_order=order,
        maker_order=_limit(MARKET, OrderAction.SELL, 50000, Decimal("1")),
        size=Decimal("0.12345678"),
        price=50000,
    )

    position = broker.get_positions(BUYER)["ABCD"]
    assert position.size == Decimal("0.12345678")
    assert position.avg_price == Decimal("50000")
    assert engine.cash[BUYER] == Decimal("100000") - Decimal("6172.839")
    assert broker.get_available_position(BUYER, "ABCD") == Decimal("0.12345678")


def _book(matching: MatchingEngine, *levels: tuple[float, int]) -> None:
    """Põe ofertas de venda da liquidez do mercado no book, do melhor preço para o pior."""
    for price, size in levels:
        matching.order_book.add(_limit(MARKET, OrderAction.SELL, price, size))


def test_market_buy_adjusts_to_the_cash_when_the_price_rises(history, captured_events):
    """Com o preço acima da prévia, a compra a mercado leva o que o caixa paga e não estoura."""
    broker, engine = _broker(buyer="1000")
    matching = MatchingEngine(broker)
    # A prévia via R$ 10 (100 unidades); na execução o melhor preço já é R$ 10,50
    _book(matching, (10.5, 200))
    order = _market(BUYER, OrderAction.BUY, 100)

    matching.submit(order)

    assert order.size == 95
    assert order.status == OrderStatus.EXECUTED
    assert engine.cash[BUYER] == Decimal("2.5")
    assert broker.get_positions(BUYER)["ABCD"].size == 95


def test_market_buy_without_cash_for_one_unit_is_rejected(history, captured_events):
    """Se nem uma unidade cabe no caixa, a compra a mercado é recusada sem mexer em nada."""
    broker, engine = _broker(buyer="5")
    matching = MatchingEngine(broker)
    _book(matching, (10, 5))

    with pytest.raises(InsufficentCashError):
        matching.submit(_market(BUYER, OrderAction.BUY, 1))

    assert engine.cash[BUYER] == Decimal("5")
    assert broker.get_positions(BUYER) == {}


def test_market_buy_by_amount_never_spends_more_than_the_amount(
    history, captured_events
):
    """A compra por valor anda pelo book e para quando o valor não paga mais uma unidade."""
    broker, engine = _broker(buyer="1000")
    matching = MatchingEngine(broker)
    _book(matching, (10, 30), (12, 100))
    order = MarketOrder(
        placed_on=date(2020, 1, 2),
        client_id=BUYER,
        ticker="ABCD",
        size=Decimal(50),
        action=OrderAction.BUY,
        budget=Decimal(500),
    )

    matching.submit(order)

    # 30 a R$ 10 (R$ 300) e 16 a R$ 12 (R$ 192): sobram R$ 8 do valor
    assert order.size == 46
    assert order.budget == Decimal(8)
    assert engine.cash[BUYER] == Decimal("508")


def test_crypto_market_buy_adjusts_to_eight_decimal_places(
    history, captured_events, monkeypatch: pytest.MonkeyPatch
):
    """Na cripto a quantidade que cabe no caixa é arredondada para baixo em oito casas."""
    broker, engine = _broker(buyer="100")
    monkeypatch.setattr(engine, "asset_class", lambda _: AssetClass.CRYPTO)
    matching = MatchingEngine(broker)
    _book(matching, (30000, 1))
    order = _market(BUYER, OrderAction.BUY, 1)

    matching.submit(order)

    assert order.size == Decimal("0.00333333")
    assert engine.cash[BUYER] == Decimal("100") - Decimal("0.00333333") * 30000


def test_strategy_market_buy_keeps_the_exact_quantity(history, captured_events):
    """A ordem de estratégia não se ajusta: sem caixa para a quantidade, é recusada."""
    broker, engine = _broker(buyer="1000")
    matching = MatchingEngine(broker)
    _book(matching, (10.5, 200))
    order = _market(BUYER, OrderAction.BUY, 100)
    order.automatic = True

    with pytest.raises(InsufficentCashError):
        matching.submit(order)

    assert engine.cash[BUYER] == Decimal("1000")


def test_cancel_ticker_returns_the_reservations_of_that_asset_only(history):
    """O desdobramento tira do book as ordens do ativo; a liquidez sintética fica."""
    history({"seller": [(EquityEventType.BUY, "8", 10)]})
    broker, engine = _broker(buyer="1000")
    matching = MatchingEngine(broker)
    buy = _limit(BUYER, OrderAction.BUY, 12, 10)
    sell = _limit(SELLER, OrderAction.SELL, 20, 10)
    liquidity = _limit(MARKET, OrderAction.SELL, 30, 5)
    for order in (buy, sell, liquidity):
        matching.submit(order)

    assert matching.cancel_ticker("ABCD") == 2
    assert matching.cancel_ticker("OTHER") == 0

    assert engine.cash[BUYER] == Decimal("1000")
    assert broker.get_available_position(SELLER, "ABCD") == 10
    assert matching.order_book.find(liquidity.id) is liquidity


def test_limit_buy_returns_the_whole_reserve_and_pays_the_executed_price(
    history, captured_events, monkeypatch
):
    """A ordem limite executada devolve a reserva inteira e grava a compra pelo preço executado, com o caixa final de sempre."""
    broker, engine = _broker(buyer="1000")
    order = _limit(BUYER, OrderAction.BUY, 12, 10)
    broker.reserve_limit_order(order)
    cash_after_reserve = engine.cash[BUYER]
    moves: list[tuple[CashflowEventType, Decimal, str | None, Decimal | None]] = []
    original = engine.add_cash

    def record(client_id, cash, event_type, *, ticker=None, quantity=None):
        moves.append((event_type, cash, ticker, quantity))
        original(client_id, cash, event_type, ticker=ticker, quantity=quantity)

    monkeypatch.setattr(engine, "add_cash", record)

    broker.execute_trade(
        taker_order=order,
        maker_order=_limit(MARKET, OrderAction.SELL, 10, 10),
        size=Decimal(10),
        price=10,
    )

    assert cash_after_reserve == Decimal("880")
    assert moves == [
        (CashflowEventType.ORDER_RESERVE_REFUND, Decimal(120), "ABCD", Decimal(10)),
        (CashflowEventType.STOCK_BUY, Decimal(-100), "ABCD", Decimal(10)),
    ]
    assert engine.cash[BUYER] == Decimal("900")
