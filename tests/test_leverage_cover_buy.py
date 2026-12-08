"""Compra com margem de quem está vendido: o Máx soma o que a recompra solta da garantia e a conferência recusa antes de mexer no caixa."""

from __future__ import annotations

from decimal import Decimal
from typing import Any, cast

import pytest

import backend.features.variable_income.matching_engine as matching_module
from backend.core.enum import OrderAction, OrderStatus
from backend.core.exceptions import InsufficentCashError
from backend.core.exceptions.http_exceptions import UnprocessableEntityError
from backend.features.variable_income.entities.order import LimitOrder, StopOrder
from backend.features.variable_income.leverage import MARGIN_BUY_WHILE_SHORT_REFUSAL
from backend.features.variable_income.matching_engine import (
    UNCOVERED_BUY_CANCEL_REASON,
    MatchingEngine,
)
from tests.test_leverage import (
    OPENED,
    PLAYER,
    TICKER,
    LeverageEngine,
    _limit,
    _market,
    _position,
    _state,
    _trade,
    isolated,  # noqa: F401
    open_short,
)


def short_with_the_guarantee_in_fixed_income() -> LeverageEngine:
    """Caixa zerado, vendido em 100 a R$ 40: a garantia de R$ 6.000 (R$ 4.500 em dinheiro e R$ 1.500 em renda fixa) está presa."""
    engine = LeverageEngine("500")
    engine.fixed_broker.daily = Decimal("1500")
    open_short(engine, 100, 40)
    assert engine.cash[PLAYER] == 0
    engine.prices[TICKER] = Decimal(40)
    return engine


def test_max_of_a_margin_buy_counts_the_guarantee_the_buyback_releases():
    """Sem margem o Máx é 150 (R$ 6.000 da garantia / R$ 40). Com margem, recomprar as 100 (R$ 4.000)
    deixa R$ 2.000 livres, que sustentam mais 100 ações com metade emprestada: o Máx é 200."""
    engine = short_with_the_guarantee_in_fixed_income()
    plain = _market(OrderAction.BUY, 1, False)
    engine.size_max_order(plain)
    assert plain.size == 150

    margin = _market(OrderAction.BUY, 1, True)
    engine.size_max_order(margin)

    assert margin.size == 200


def test_the_margin_buy_of_200_is_executed_and_the_boleta_limit_allows_it():
    """O jogo executa a compra de 200 com margem (recompra as 100 e abre 100 compradas); o teto da boleta a mercado tem de deixá-la passar."""
    engine = short_with_the_guarantee_in_fixed_income()
    order = _market(OrderAction.BUY, 200, True)

    assert engine.broker.market_buy_limit(order, 40.0) == 200

    _trade(engine, order, 40)
    assert _position(engine).size == 100


def test_preview_of_a_margin_buy_max_matches_the_account():
    engine = short_with_the_guarantee_in_fixed_income()
    # A prévia só precisa do Máx: o patrimônio fica fora do cenário
    cast(Any, engine).assets_value = lambda _client: Decimal(1)

    preview = engine.preview_order(
        PLAYER, TICKER, OrderAction.BUY, None, None, max_size=True, leveraged=True
    )

    assert preview.max_quantity == 200


def test_a_margin_buy_above_what_the_account_pays_is_refused_without_touching_the_short():
    """Comprar 250 com margem passa da conta (o Máx é 200): a recusa deixa a venda a descoberto, a garantia e o caixa como estavam."""
    engine = short_with_the_guarantee_in_fixed_income()

    with pytest.raises(InsufficentCashError):
        _trade(engine, _market(OrderAction.BUY, 250, True), 40)

    assert _position(engine).size == -100
    assert _state(engine).guarantee == Decimal("6000")
    assert engine.cash[PLAYER] == 0


# =========================
# Recompra pendente: a garantia da venda paga a ordem
# =========================

OTHER_TICKER = "WXYZ3"


def pending_buy(size: int, price: float) -> LimitOrder:
    return _limit(OrderAction.BUY, price, size, client_id=PLAYER)


def pending_stop_buy(size: int, trigger: float, price: float | None = None):
    return StopOrder(
        placed_on=OPENED,
        client_id=PLAYER,
        ticker=TICKER,
        size=Decimal(size),
        action=OrderAction.BUY,
        trigger_price=trigger,
        price=price,
    )


def fill(engine: LeverageEngine, order: LimitOrder, size: int | None = None) -> None:
    """O mercado vende à ordem pendente do jogador ao preço dela."""
    quantity = int(order.remaining) if size is None else size
    engine.broker.execute_trade(
        taker_order=_limit(OrderAction.SELL, order.price, quantity),
        maker_order=order,
        size=Decimal(quantity),
        price=order.price,
    )


@pytest.mark.parametrize("size", [50, 100])
def test_resting_buyback_with_zero_cash_is_accepted_and_executes(size: int):
    """Caixa zerado: a garantia solta pela recompra (R$ 6.000 nas 100) paga a limitada de metade ou de tudo, sem tirar nada do caixa na reserva."""
    engine = short_with_the_guarantee_in_fixed_income()
    order = pending_buy(size, 40)

    engine.broker.reserve_limit_order(order)

    assert engine.cash[PLAYER] == 0
    assert order.reserved_cash == 0
    assert _state(engine).guarantee == Decimal("6000")

    fill(engine, order)

    assert engine.cash[PLAYER] >= 0
    if size == 100:
        assert TICKER not in engine.broker.get_positions(PLAYER)
        assert engine.leverage.state(PLAYER, TICKER) is None
    else:
        assert _position(engine).size == -50
        assert _state(engine).guarantee == Decimal("3000")


def test_resting_stop_buyback_with_zero_cash_is_accepted_and_executes():
    """A stop de recompra também conta a garantia: com caixa zerado é aceita e, disparada como limitada, executa."""
    engine = short_with_the_guarantee_in_fixed_income()
    stop = pending_stop_buy(100, 39, 40)

    engine.broker.reserve_limit_order(stop)

    assert engine.cash[PLAYER] == 0
    assert stop.reserved_cash == 0

    matching = MatchingEngine(engine.broker)
    matching._fire_stop_limit(stop, 40)
    resting = matching.order_book.find(stop.id)
    assert isinstance(resting, LimitOrder)
    fill(engine, resting)

    assert TICKER not in engine.broker.get_positions(PLAYER)


def test_resting_buyback_pays_only_what_the_guarantee_does_not_cover():
    """Recomprar as 100 a R$ 80 (R$ 8.000) com R$ 6.000 de garantia reserva os R$ 2.000 que faltam e devolve só isso ao cancelar."""
    engine = short_with_the_guarantee_in_fixed_income()
    engine.cash[PLAYER] = Decimal("2500")
    order = pending_buy(100, 80)

    engine.broker.reserve_limit_order(order)

    assert order.reserved_cash == Decimal("2000")
    assert engine.cash[PLAYER] == Decimal("500")

    engine.broker.release_limit_order(order)

    assert engine.cash[PLAYER] == Decimal("2500")
    assert _state(engine).guarantee == Decimal("6000")


def test_resting_buyback_above_cash_plus_guarantee_is_refused():
    """A recompra de R$ 8.000 com R$ 6.000 de garantia e R$ 1.000 de caixa passa da conta."""
    engine = short_with_the_guarantee_in_fixed_income()
    engine.cash[PLAYER] = Decimal("1000")

    with pytest.raises(InsufficentCashError):
        engine.broker.reserve_limit_order(pending_buy(100, 80))

    assert engine.cash[PLAYER] == Decimal("1000")


def test_second_resting_buyback_does_not_count_the_same_guarantee():
    """Duas recompras de 50 repartem a garantia das 100 vendidas; uma terceira de 50 não tem mais garantia a contar."""
    engine = short_with_the_guarantee_in_fixed_income()

    engine.broker.reserve_limit_order(pending_buy(50, 40))
    engine.broker.reserve_limit_order(pending_buy(50, 40))

    with pytest.raises(InsufficentCashError):
        engine.broker.reserve_limit_order(pending_buy(50, 40))

    assert engine.cash[PLAYER] == 0


def test_second_resting_buyback_of_the_whole_short_is_refused():
    """A primeira recompra de 100 já conta a garantia inteira: a segunda só tem o caixa, que é zero."""
    engine = short_with_the_guarantee_in_fixed_income()
    engine.broker.reserve_limit_order(pending_buy(100, 40))

    with pytest.raises(InsufficentCashError):
        engine.broker.reserve_limit_order(pending_buy(100, 40))


def test_canceling_a_resting_buyback_gives_its_share_of_the_guarantee_to_the_next():
    """Cancelada a primeira recompra, a garantia que ela contava volta a valer para a seguinte."""
    engine = short_with_the_guarantee_in_fixed_income()
    first = pending_buy(100, 40)
    engine.broker.reserve_limit_order(first)

    engine.broker.release_limit_order(first)
    engine.broker.reserve_limit_order(pending_buy(100, 40))


def test_resting_buyback_is_canceled_with_the_reserve_back_when_the_short_ends(
    monkeypatch: pytest.MonkeyPatch,
):
    """A recompra que reservou R$ 2.000 contando a garantia é cancelada quando uma recompra a mercado encerra a venda: a reserva volta ao caixa e o jogador é avisado."""
    notices: list[dict[str, Any]] = []
    monkeypatch.setattr(
        matching_module, "notify", lambda **kwargs: notices.append(kwargs)
    )
    engine = short_with_the_guarantee_in_fixed_income()
    engine.cash[PLAYER] = Decimal("2000")
    matching = MatchingEngine(engine.broker)
    order = pending_buy(100, 80)
    engine.broker.reserve_limit_order(order)
    matching.order_book.add(order)
    assert engine.cash[PLAYER] == 0

    _trade(engine, _market(OrderAction.BUY, 100, False), 40)

    assert order.status is OrderStatus.CANCELED
    assert matching.order_book.find(order.id) is None
    # R$ 4.500 de dinheiro da garantia pagam as 100 a R$ 40; sobram R$ 500 e a reserva de R$ 2.000
    assert engine.cash[PLAYER] == Decimal("2500")
    assert any(UNCOVERED_BUY_CANCEL_REASON in str(notice) for notice in notices)


def test_resting_buyback_that_reserved_the_full_price_stays_when_the_short_ends(
    monkeypatch: pytest.MonkeyPatch,
):
    """A limitada que segurou o preço inteiro do caixa não dependia da garantia: continua depois que a venda acaba."""
    monkeypatch.setattr(matching_module, "notify", lambda **_: None)
    engine = short_with_the_guarantee_in_fixed_income()
    engine.cash[PLAYER] = Decimal("4000")
    matching = MatchingEngine(engine.broker)
    # Outro ativo: a ordem não conta a garantia da venda do TICKER
    order = LimitOrder(
        placed_on=OPENED,
        client_id=PLAYER,
        ticker=OTHER_TICKER,
        price=40,
        size=Decimal(100),
        action=OrderAction.BUY,
    )
    engine.broker.reserve_limit_order(order)
    matching.order_book.add(order)

    _trade(engine, _market(OrderAction.BUY, 100, False), 40)

    assert order.status is not OrderStatus.CANCELED
    assert matching.order_book.find(order.id) is order


def test_resting_buy_of_another_asset_looks_only_at_the_cash():
    """A garantia da venda de um ativo não paga a compra limitada de outro: com caixa zerado ela é recusada, e com R$ 4.000 reserva os R$ 4.000."""
    engine = short_with_the_guarantee_in_fixed_income()

    def other(size: int) -> LimitOrder:
        return LimitOrder(
            placed_on=OPENED,
            client_id=PLAYER,
            ticker=OTHER_TICKER,
            price=40,
            size=Decimal(size),
            action=OrderAction.BUY,
        )

    with pytest.raises(InsufficentCashError):
        engine.broker.reserve_limit_order(other(100))

    engine.cash[PLAYER] = Decimal("4000")
    order = other(100)
    engine.broker.reserve_limit_order(order)

    assert order.reserved_cash == Decimal("4000")
    assert engine.cash[PLAYER] == 0


def test_resting_buy_without_a_short_looks_only_at_the_cash():
    """Sem venda a descoberto, a limitada segura o preço inteiro do caixa."""
    engine = LeverageEngine("5000")
    order = pending_buy(100, 40)

    engine.broker.reserve_limit_order(order)

    assert order.reserved_cash == Decimal("4000")
    assert engine.cash[PLAYER] == Decimal("1000")


def test_resting_margin_buy_of_a_short_stays_refused():
    """A limitada com margem de quem está vendido continua recusada, na reserva, no Máx e na prévia."""
    engine = short_with_the_guarantee_in_fixed_income()
    order = _limit(OrderAction.BUY, 40, 10, client_id=PLAYER, leveraged=True)

    with pytest.raises(UnprocessableEntityError, match=MARGIN_BUY_WHILE_SHORT_REFUSAL):
        engine.broker.reserve_limit_order(order)

    cast(Any, engine).assets_value = lambda _client: Decimal(1)
    preview = engine.preview_order(
        PLAYER, TICKER, OrderAction.BUY, None, 40.0, max_size=True, leveraged=True
    )
    assert preview.max_quantity == 0
    assert preview.leverage is not None
    assert preview.leverage.refusal == MARGIN_BUY_WHILE_SHORT_REFUSAL


def test_max_and_preview_of_a_resting_buy_sum_the_guarantee_like_the_check():
    """O teto da boleta da limitada de quem está vendido (caixa R$ 0, R$ 6.000 de garantia, R$ 40) é 150, o mesmo da checagem."""
    engine = short_with_the_guarantee_in_fixed_income()
    cast(Any, engine).assets_value = lambda _client: Decimal(1)

    preview = engine.preview_order(
        PLAYER, TICKER, OrderAction.BUY, None, 40.0, max_size=True
    )

    assert preview.max_quantity == 150
    engine.broker.reserve_limit_order(pending_buy(150, 40))
    assert engine.cash[PLAYER] == 0


def test_resting_buy_one_above_the_max_is_refused():
    engine = short_with_the_guarantee_in_fixed_income()

    with pytest.raises(InsufficentCashError):
        engine.broker.reserve_limit_order(pending_buy(151, 40))
