from __future__ import annotations

import uuid
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

from backend.core.enum import OrderAction, OrderOwner, PlayerKind
from backend.core.runtime.simulation_manager import SimulationManager
from backend.core.runtime.user_manager import UserManager
from backend.features.variable_income.entities.order import (
    FUND_ISSUER_CLIENT_ID,
    MARKET_CLIENT_ID,
    MARKET_MAKER_CLIENT_ID,
    LimitOrder,
    StopOrder,
)
from backend.features.variable_income.order_book import OrderBook

T0 = datetime(2020, 1, 6, tzinfo=UTC)


def _limit(
    price: float,
    action: OrderAction,
    *,
    ticker: str = "ABCD",
    seconds: int = 0,
) -> LimitOrder:
    return LimitOrder(
        placed_on=date(2020, 1, 2),
        client_id=uuid.uuid4(),
        ticker=ticker,
        price=price,
        size=Decimal(1),
        action=action,
        created_at=T0 + timedelta(seconds=seconds),
    )


def test_best_buy_is_highest_price():
    """Melhor compra é a de maior preço."""
    book = OrderBook()
    best = _limit(11, OrderAction.BUY)
    book.add(_limit(10, OrderAction.BUY))
    book.add(best)
    book.add(_limit(9, OrderAction.BUY))

    assert book.best_buy("ABCD") is best


def test_best_sell_is_lowest_price():
    """Melhor venda é a de menor preço."""
    book = OrderBook()
    best = _limit(9, OrderAction.SELL)
    book.add(_limit(10, OrderAction.SELL))
    book.add(best)

    assert book.best_sell("ABCD") is best


def test_same_price_older_order_wins():
    """No mesmo preço, a ordem mais antiga tem prioridade."""
    book = OrderBook()
    newer = _limit(10, OrderAction.SELL, seconds=5)
    older = _limit(10, OrderAction.SELL, seconds=1)
    book.add(newer)
    book.add(older)

    assert book.best_sell("ABCD") is older


def test_removed_order_is_skipped_as_best():
    """Ordem removida some do topo, da busca e da listagem."""
    book = OrderBook()
    top = _limit(9, OrderAction.SELL)
    next_best = _limit(10, OrderAction.SELL)
    book.add(top)
    book.add(next_best)

    book.remove(top)

    assert book.best_sell("ABCD") is next_best
    assert book.find(top.id) is None
    assert book.get_orders("ABCD") == [next_best]


def test_empty_side_has_no_best():
    """Lado sem ordens não tem melhor oferta."""
    book = OrderBook()
    book.add(_limit(10, OrderAction.SELL))

    assert book.best_buy("ABCD") is None
    assert book.best_sell("WXYZ") is None


def test_get_orders_lists_both_sides_of_one_ticker():
    """Listagem traz compras e vendas do ticker pedido, e só dele."""
    book = OrderBook()
    buy = _limit(9, OrderAction.BUY)
    sell = _limit(11, OrderAction.SELL)
    book.add(buy)
    book.add(sell)
    book.add(_limit(5, OrderAction.BUY, ticker="WXYZ"))

    assert book.get_orders("ABCD") == [buy, sell]
    assert book.find(buy.id) is buy


def test_order_dto_carries_the_game_day_of_creation():
    """O "quando" da ordem é o dia da partida, não o relógio real."""
    order = LimitOrder(
        placed_on=date(2023, 5, 17),
        client_id=MARKET_CLIENT_ID,
        ticker="ABCD",
        price=10,
        size=Decimal(1),
        action=OrderAction.BUY,
    )

    assert order.to_dto().placed_on == date(2023, 5, 17)


def test_get_orders_follows_matching_priority():
    """Compras do maior para o menor preço, vendas do menor para o maior, e a mais antiga primeiro no empate."""
    book = OrderBook()
    buy_low = _limit(9, OrderAction.BUY, seconds=0)
    buy_high_late = _limit(11, OrderAction.BUY, seconds=5)
    buy_high_early = _limit(11, OrderAction.BUY, seconds=1)
    sell_high = _limit(14, OrderAction.SELL, seconds=0)
    sell_low = _limit(12, OrderAction.SELL, seconds=3)
    for order in (buy_low, buy_high_late, sell_high, buy_high_early, sell_low):
        book.add(order)

    assert book.get_orders("ABCD") == [
        buy_high_early,
        buy_high_late,
        buy_low,
        sell_low,
        sell_high,
    ]


def test_get_orders_skips_removed_orders_in_priority_order():
    """Ordem removida não aparece, e as demais seguem a prioridade."""
    book = OrderBook()
    top = _limit(11, OrderAction.BUY)
    next_best = _limit(10, OrderAction.BUY)
    book.add(next_best)
    book.add(top)

    book.remove(top)

    assert book.get_orders("ABCD") == [next_best]


def test_synthetic_owners_are_named_and_have_no_color():
    """Mercado, formador e oferta pública são donos sintéticos: sem cor e com o tipo de cada um."""
    for client_id, nickname, owner in (
        (MARKET_CLIENT_ID, "Mercado", OrderOwner.MARKET),
        (MARKET_MAKER_CLIENT_ID, "Formador de mercado", OrderOwner.FUND_MAKER),
        (FUND_ISSUER_CLIENT_ID, "Oferta pública", OrderOwner.FUND_ISSUER),
    ):
        order = _limit(10, OrderAction.BUY)
        order.client_id = client_id

        dto = order.to_dto()

        assert (dto.player_nickname, dto.owner, dto.player_color) == (
            nickname,
            owner,
            None,
        )


def test_bot_order_dto_flags_the_robot(monkeypatch):
    """A ordem de um jogador sem pessoa por trás sai marcada como de robô."""
    bot = SimpleNamespace(id=7, nickname="Surfista", kind=PlayerKind.BOT)
    monkeypatch.setattr(
        UserManager, "get_player", classmethod(lambda cls, _client_id: bot)
    )
    monkeypatch.setattr(
        UserManager, "get_player_color", classmethod(lambda cls, _player_id: "teal")
    )

    dto = _limit(10, OrderAction.BUY).to_dto()

    assert (dto.player_nickname, dto.owner, dto.player_color) == (
        "Surfista",
        OrderOwner.BOT,
        "teal",
    )


def test_player_order_dto_carries_the_player_color(monkeypatch):
    """O jogador aparece com o apelido e a cor da paleta dele."""
    player = SimpleNamespace(id=3, nickname="Ana", kind=PlayerKind.HUMAN)
    monkeypatch.setattr(
        UserManager, "get_player", classmethod(lambda cls, _client_id: player)
    )
    monkeypatch.setattr(
        UserManager, "get_player_color", classmethod(lambda cls, _player_id: "chart-2")
    )

    dto = _limit(10, OrderAction.BUY).to_dto()

    assert (dto.player_nickname, dto.owner, dto.player_color) == (
        "Ana",
        OrderOwner.PLAYER,
        "chart-2",
    )


def test_fund_account_order_dto_names_the_fund(monkeypatch):
    """A ordem da conta de uma gestora sai com o nome dela, sem cor de jogador."""
    order = _limit(10, OrderAction.BUY)
    monkeypatch.setattr(
        SimulationManager,
        "_fund_names",
        {order.client_id: "Aurora Gestão"},
    )

    dto = order.to_dto()

    assert (dto.player_nickname, dto.owner, dto.player_color) == (
        "Aurora Gestão",
        OrderOwner.FUND,
        None,
    )


def test_best_sell_with_skip_returns_the_next_in_priority():
    """A melhor venda recusada fica no book e a próxima na prioridade preço-tempo é devolvida."""
    book = OrderBook()
    skipped = _limit(9, OrderAction.SELL)
    cheap_late = _limit(10, OrderAction.SELL, seconds=5)
    cheap_early = _limit(10, OrderAction.SELL, seconds=1)
    for order in (cheap_late, skipped, cheap_early, _limit(11, OrderAction.SELL)):
        book.add(order)

    assert book.best_sell("ABCD", lambda order: order is skipped) is cheap_early
    assert book.best_sell("ABCD") is skipped
    assert book.find(skipped.id) is skipped


def test_best_buy_with_skip_returns_the_next_in_priority():
    """A melhor compra recusada fica no book e a próxima na prioridade é devolvida."""
    book = OrderBook()
    skipped = _limit(11, OrderAction.BUY)
    next_best = _limit(10, OrderAction.BUY)
    book.add(next_best)
    book.add(skipped)
    book.add(_limit(9, OrderAction.BUY))

    assert book.best_buy("ABCD", lambda order: order is skipped) is next_best


def test_skip_that_refuses_every_order_has_no_best():
    """Sem ordem aceita pelo skip, não há melhor; as ordens seguem no book."""
    book = OrderBook()
    book.add(_limit(10, OrderAction.SELL))
    book.add(_limit(11, OrderAction.SELL))

    assert book.best_sell("ABCD", lambda _order: True) is None
    assert len(book.get_orders("ABCD")) == 2


def test_best_with_skip_ignores_removed_orders():
    """Ordens removidas não voltam como próxima da recusada."""
    book = OrderBook()
    skipped = _limit(9, OrderAction.SELL)
    removed = _limit(10, OrderAction.SELL)
    kept = _limit(11, OrderAction.SELL)
    for order in (skipped, removed, kept):
        book.add(order)
    book.remove(removed)

    assert book.best_sell("ABCD", lambda order: order is skipped) is kept


def test_skip_is_not_consulted_when_the_side_is_empty():
    """Lado vazio devolve nulo sem chamar o skip."""
    book = OrderBook()

    def never_called(_order: LimitOrder) -> bool:
        raise AssertionError("skip consultado em lado vazio")

    assert book.best_sell("ABCD", never_called) is None


def _stop(client_id: uuid.UUID) -> StopOrder:
    return StopOrder(
        placed_on=date(2020, 1, 2),
        client_id=client_id,
        ticker="ABCD",
        size=Decimal(1),
        action=OrderAction.SELL,
        trigger_price=9,
    )


def test_orders_of_lists_only_the_owners_orders_limits_first_then_stops():
    """As ordens de um cliente saem na ordem de chegada, as limitadas antes das stop, sem as dos outros."""
    book = OrderBook()
    owner = uuid.uuid4()
    first = _limit(10, OrderAction.BUY)
    second = _limit(11, OrderAction.SELL)
    first.client_id = second.client_id = owner
    stop = _stop(owner)
    book.add_stop(stop)
    book.add(first)
    book.add(_limit(12, OrderAction.BUY))
    book.add(second)

    assert book.orders_of(owner) == [first, second, stop]
    assert book.orders_of(uuid.uuid4()) == []


def test_orders_of_follows_removals_and_the_stop_that_becomes_limit():
    """Remover a ordem tira do índice do dono; a stop que dispara vira limitada com a mesma id."""
    book = OrderBook()
    owner = uuid.uuid4()
    resting = _limit(10, OrderAction.BUY)
    resting.client_id = owner
    stop = _stop(owner)
    book.add(resting)
    book.add_stop(stop)

    book.remove(stop)
    triggered = _limit(9, OrderAction.SELL)
    triggered.client_id = owner
    triggered.id = stop.id
    book.add(triggered)

    assert book.orders_of(owner) == [resting, triggered]

    book.remove(resting)
    book.remove(triggered)

    assert book.orders_of(owner) == []
    assert book.all_open() == []


def test_add_all_leaves_the_book_as_adding_one_by_one():
    """O lote entra com o mesmo book e o mesmo índice de dono que `add` ordem a ordem, de donos alternados."""
    one_by_one, batched = OrderBook(), OrderBook()
    owners = [uuid.uuid4(), uuid.uuid4()]
    orders = [
        _limit(10 + i % 3, OrderAction.BUY if i % 2 else OrderAction.SELL, seconds=i)
        for i in range(8)
    ]
    for i, order in enumerate(orders):
        order.client_id = owners[i % 2]
    for order in orders:
        one_by_one.add(order)
    batched.add_all(orders)

    assert batched.get_orders("ABCD") == one_by_one.get_orders("ABCD")
    for owner in owners:
        assert batched.orders_of(owner) == one_by_one.orders_of(owner)
    assert batched.best_buy("ABCD") is one_by_one.best_buy("ABCD")
    assert batched.best_sell("ABCD") is one_by_one.best_sell("ABCD")


def test_discard_all_removes_the_resting_orders_and_ignores_the_gone():
    """O lote sai do book e do índice do dono; ordem que já saiu não atrapalha, e o dono sem ordens deixa o índice."""
    book = OrderBook()
    owner = uuid.uuid4()
    mine = [_limit(10 + i, OrderAction.BUY, seconds=i) for i in range(3)]
    other = _limit(20, OrderAction.SELL)
    for order in mine:
        order.client_id = owner
    book.add_all(mine)
    book.add(other)
    book.remove(mine[1])

    book.discard_all([order.id for order in mine])

    assert book.get_orders("ABCD") == [other]
    assert book.orders_of(owner) == []
    assert owner not in book._limits_by_client
    assert book.best_buy("ABCD") is None
